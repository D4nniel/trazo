// Build with build.cmd. No keyboard hooks, clipboard, form values, screenshots or network.
using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Windows.Automation;
using System.Windows.Forms;

internal static class Approved {
    // Match the entire accessible name. Never include the source string in output.
    private static readonly Dictionary<string,string> Labels = new Dictionary<string,string>(StringComparer.OrdinalIgnoreCase) {
        {"Save","save"},{"Guardar","save"},{"Save as","save_as"},{"Guardar como","save_as"},
        {"Open","open"},{"Abrir","open"},{"New","new"},{"Nuevo","new"},{"Nueva","new"},
        {"Export","export"},{"Exportar","export"},{"Import","import"},{"Importar","import"},
        {"Print","print"},{"Imprimir","print"},{"Preview","preview"},{"Vista previa","preview"},
        {"Cancel","cancel"},{"Cancelar","cancel"},{"Close","close"},{"Cerrar","close"},
        {"Next","next"},{"Siguiente","next"},{"Back","back"},{"Atrás","back"},
        {"Previous","previous"},{"Anterior","previous"},{"Continue","continue"},{"Continuar","continue"},
        {"Add","add"},{"Agregar","add"},{"Añadir","add"},{"Undo","undo"},{"Deshacer","undo"},
        {"Redo","redo"},{"Rehacer","redo"},{"Apply","apply"},{"Aplicar","apply"},
        {"Refresh","refresh"},{"Actualizar","refresh"},{"Scan","scan"},{"Escanear","scan"},
        {"Rotate","rotate"},{"Girar","rotate"},{"Settings","settings"},{"Configuración","settings"},
        {"Zoom in","in"},{"Acercar","in"},{"Zoom out","out"},{"Alejar","out"},
        {"File","file"},{"Archivo","file"},{"Edit","edit"},{"Editar","edit"},{"View","view"},{"Ver","view"},
        {"OK","ok"},{"Aceptar","ok"},{"Finish","finish"},{"Finalizar","finish"},
        {"Intercalar","mix"},{"Guardar copia","copy_pdf"}
    };
    public static string Code(string name, bool password, bool allowedType) {
        if (password || !allowedType || String.IsNullOrEmpty(name) || name.Length>40) return null;
        string code;
        return Labels.TryGetValue(name.Trim(' ','&','.','…'),out code) ? code : null;
    }
}

internal sealed class ControlsWindow : Form {
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint processId);
    readonly Label status = new Label();
    readonly ListBox rows = new ListBox();
    readonly Button arm = new Button(), stop = new Button(), save = new Button(), clear = new Button();
    readonly System.Windows.Forms.Timer timer = new System.Windows.Forms.Timer();
    readonly List<string> events = new List<string>();
    readonly System.Diagnostics.Stopwatch watch = new System.Diagnostics.Stopwatch();
    IntPtr target = IntPtr.Zero;
    int seconds = 0;
    DateTime due;
    volatile int generation;
    long last;
    string lastCode;

    public ControlsWindow() {
        Text="Trazo  /  Controles de Windows";
        Font=new Font("Segoe UI",10f);
        ClientSize=new Size(530,417);
        FormBorderStyle=FormBorderStyle.FixedDialog;
        MaximizeBox=false; TopMost=true;
        StartPosition=FormStartPosition.CenterScreen;
        Label note = new Label();
        note.SetBounds(16,12,496,76);
        note.Text="Al iniciar tendrás 5 segundos para activar la ventana elegida. Solo se identifican botones y opciones de menú conocidos. Al salir de esa ventana termina la toma. Evita programas con datos sensibles.";
        status.SetBounds(16,91,500,38);
        status.ForeColor=Color.DarkBlue;
        rows.SetBounds(16,135,498,205);
        arm.SetBounds(16,354,151,42); arm.Text="Iniciar en 5 s";
        stop.SetBounds(174,354,95,42); stop.Text="Detener";
        save.SetBounds(276,354,130,42); save.Text="Guardar JSON";
        clear.SetBounds(413,354,102,42); clear.Text="Descartar";
        Controls.AddRange(new Control[]{note,status,rows,arm,stop,save,clear});
        arm.Click+=delegate {
            seconds=5; due=DateTime.UtcNow.AddSeconds(5);
            status.Text="Activa la ventana de destino en 5 segundos…";
            arm.Enabled=save.Enabled=clear.Enabled=false;
            stop.Enabled=true;
        };
        stop.Click+=delegate {End("Captura finalizada.");};
        clear.Click+=delegate {
            events.Clear();rows.Items.Clear();watch.Reset();lastCode=null;
            End("Se descartaron todos los pasos.");
        };
        save.Click+=delegate {
            using(SaveFileDialog dlg=new SaveFileDialog()) {
                dlg.Filter="Trazo (*.json)|*.json";dlg.FileName="controles.json";
                if(dlg.ShowDialog()!=DialogResult.OK)return;
                try {
                    using(FileStream file = new FileStream(dlg.FileName,FileMode.CreateNew,FileAccess.Write))
                    using(StreamWriter writer = new StreamWriter(file,new UTF8Encoding(false))) {
                        writer.Write("{\"version\":1,\"events\":["+String.Join(",",events.ToArray())+"]}");
                    }
                    status.Text="Listo. Importa este JSON en el grabador de Trazo.";
                } catch {status.Text="Usa una ubicación permitida y un nombre de archivo nuevo.";}
            }
        };
        timer.Interval=90;timer.Tick+=Tick;
        FormClosing+=delegate {timer.Stop();End("Fin.");};
        End("Sin captura. Ningún paso guardado en disco.");
        timer.Start();
    }
    void End(string why) {
        generation++; target=IntPtr.Zero;seconds=0;watch.Stop();
        status.ForeColor=Color.DarkBlue;status.Text=why;
        stop.Enabled=false;arm.Enabled=true;save.Enabled=clear.Enabled=events.Count>0;
    }
    void Tick(object sender,EventArgs args) {
        if(target!=IntPtr.Zero && GetForegroundWindow()!=target) {
            End("Foco cambiado. Captura finalizada.");return;
        }
        if(seconds<=0)return;
        seconds=(int)Math.Ceiling((due-DateTime.UtcNow).TotalSeconds);
        if(seconds>0){status.Text="Activa la ventana elegida. Quedan "+seconds+" s.";return;}
        IntPtr win=GetForegroundWindow();
        uint pid;
        GetWindowThreadProcessId(win,out pid);
        if(win==IntPtr.Zero||win==Handle||pid==0||pid==System.Diagnostics.Process.GetCurrentProcess().Id){
            End("Elige una aplicación distinta de Trazo.");return;
        }
        target=win;
        int session=++generation;
        status.Text="Conectando a los controles…";
        ThreadPool.QueueUserWorkItem(delegate {Subscribe(win,(int)pid,session);});
    }
    void Subscribe(IntPtr win,int pid,int session) {
        AutomationElement root=null;
        AutomationEventHandler clicked=delegate(object sender,AutomationEventArgs e){
            if(session!=generation||GetForegroundWindow()!=win)return;
            try {
                AutomationElement element=sender as AutomationElement;
                if(element==null)return;
                AutomationElement.AutomationElementInformation x=element.Current;
                if(x.ProcessId!=pid||x.IsPassword||x.IsOffscreen)return;
                ControlType t=x.ControlType;
                if(t!=ControlType.Button&&t!=ControlType.MenuItem)return;
                string code=Approved.Code(x.Name,false,true);
                if(code==null||session!=generation||GetForegroundWindow()!=win)return;
                BeginInvoke((Action)delegate {
                    if(session!=generation||GetForegroundWindow()!=win||!watch.IsRunning)return;
                    long ms=watch.ElapsedMilliseconds;
                    if(lastCode==code&&ms-last<300)return;
                    last=ms;lastCode=code;
                    events.Add("{\"code\":\""+code+"\",\"ms\":"+ms+"}");
                    rows.Items.Add((ms/1000)+" s   /   "+code);
                    rows.TopIndex=rows.Items.Count-1;
                    if(events.Count>=150)End("Límite de 150 acciones. Guarda o descarta la lista.");
                });
            }catch(ElementNotAvailableException){}catch(InvalidOperationException){}catch(COMException){}
        };
        try {
            root=AutomationElement.FromHandle(win);
            if(root==null||root.Current.ProcessId!=pid||session!=generation)throw new InvalidOperationException();
            Automation.AddAutomationEventHandler(InvokePattern.InvokedEvent,root,TreeScope.Subtree,clicked);
            BeginInvoke((Action)delegate {
                if(session!=generation)return;
                watch.Start();status.ForeColor=Color.Firebrick;
                status.Text="● Registrando controles de una ventana. Cambia de ventana para detener.";
            });
            while(generation==session&&GetForegroundWindow()==win)Thread.Sleep(50);
        } catch {
            if(!IsDisposed)BeginInvoke((Action)delegate {if(generation==session)End("Esta ventana no admite captura de controles.");});
        } finally {
            if(root!=null)try{Automation.RemoveAutomationEventHandler(InvokePattern.InvokedEvent,root,clicked);}catch{}
            if(!IsDisposed&&generation==session)BeginInvoke((Action)delegate {if(generation==session)End("Fin de la captura.");});
        }
    }
    [STAThread] public static int Main(string[] args) {
        if(args.Length==1&&args[0]=="--self-test"){
            if(Approved.Code("Guardar",false,true)!="save"||Approved.Code("Next",false,true)!="next"
              ||Approved.Code("Guardar detalle",false,true)!=null||Approved.Code("OK",true,true)!=null
              ||Approved.Code("OK",false,false)!=null)return 1;
            return 0;
        }
        Application.EnableVisualStyles();
        Application.Run(new ControlsWindow());return 0;
    }
}
