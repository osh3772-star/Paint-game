using System;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Threading;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Media.Imaging;
using System.Windows.Shapes;
using System.Windows.Threading;
using Path=System.IO.Path;
[assembly:AssemblyTitle("JellyDrift")]
[assembly:AssemblyProduct("JellyDrift")]

sealed class Launcher : Window {
    static readonly Color Ink=Color.FromRgb(13,13,16),Lime=Color.FromRgb(214,240,6),Paper=Color.FromRgb(255,253,240);
    static FontFamily Face;
    static readonly string Here=AppDomain.CurrentDomain.BaseDirectory;
    // In the project the game lies in Builds\Windows, in a friend's folder in Game.
    static readonly string Game=new[]{"Builds\\Windows","Game","."}.Select(d=>Path.GetFullPath(Path.Combine(Here,d,"JellyDrift.exe"))).FirstOrDefault(File.Exists);
    readonly TextBlock status;
    readonly Border play,pack;
    readonly Image[] views=new Image[2];
    int view;
    bool busy;

    static ImageSource Picture(string name) {return new BitmapImage(new Uri("pack://application:,,,/"+name));}
    static SolidColorBrush Tone(Color c,double a=1) {return new SolidColorBrush(Color.FromArgb((byte)(255*a),c.R,c.G,c.B));}
    static TextBlock Text(string s,double size,Color c) {
        return new TextBlock{Text=s,FontFamily=Face,FontSize=size,Foreground=Tone(c),VerticalAlignment=VerticalAlignment.Center,HorizontalAlignment=HorizontalAlignment.Center};
    }
    static Border Plate(string label,double size,double w,double h,Color back,Color front,double tilt,Action act) {
        var scale=new ScaleTransform(1,1);
        var b=new Border{Width=w,Height=h,Background=Tone(back),CornerRadius=new CornerRadius(5),Cursor=Cursors.Hand,Child=Text(label,size,front),
            RenderTransformOrigin=new Point(.5,.5),RenderTransform=new TransformGroup{Children={new RotateTransform(tilt),scale}},
            Effect=new System.Windows.Media.Effects.DropShadowEffect{BlurRadius=0,ShadowDepth=7,Direction=305,Opacity=.75}};
        Action<double> grow=to=>{
            var a=new DoubleAnimation(to,TimeSpan.FromSeconds(.18)){EasingFunction=new BackEase{Amplitude=.9,EasingMode=EasingMode.EaseOut}};
            scale.BeginAnimation(ScaleTransform.ScaleXProperty,a);scale.BeginAnimation(ScaleTransform.ScaleYProperty,a);
        };
        b.MouseEnter+=(s,e)=>grow(1.05);b.MouseLeave+=(s,e)=>grow(1);
        b.MouseLeftButtonDown+=(s,e)=>{grow(.95);e.Handled=true;};
        b.MouseLeftButtonUp+=(s,e)=>{grow(1.05);act();};
        return b;
    }
    static void Put(Canvas c,UIElement e,double x,double y) {Canvas.SetLeft(e,x);Canvas.SetTop(e,y);c.Children.Add(e);}

    Launcher() {
        Title="JellyDrift";Width=1120;Height=630;WindowStyle=WindowStyle.None;ResizeMode=ResizeMode.CanMinimize;AllowsTransparency=true;Background=Brushes.Transparent;
        WindowStartupLocation=WindowStartupLocation.CenterScreen;Icon=Picture("icon.png");UseLayoutRounding=true;
        var root=new Canvas{Width=1120,Height=630,Clip=new RectangleGeometry(new Rect(0,0,1120,630),14,14),Background=Tone(Ink)};
        for(int i=0;i<2;i++) {
            views[i]=new Image{Width=1120,Height=630,Stretch=Stretch.UniformToFill,Opacity=0,RenderTransformOrigin=new Point(.5,.5),RenderTransform=new ScaleTransform(1,1)};
            RenderOptions.SetBitmapScalingMode(views[i],BitmapScalingMode.HighQuality);root.Children.Add(views[i]);
        }
        Put(root,new Rectangle{Width=1120,Height=300,Fill=new LinearGradientBrush(Color.FromArgb(0,13,13,16),Color.FromArgb(235,13,13,16),90)},0,330);
        var name=new Border{Background=Tone(Lime),Padding=new Thickness(24,0,24,6),Child=Text("JELLY DRIFT",44,Ink),RenderTransform=new RotateTransform(-3)};
        Put(root,name,38,44);
        play=Plate("게임 시작",38,300,92,Lime,Ink,-2,Play);Put(root,play,44,488);
        pack=Plate("친구용 압축 만들기",19,220,52,Ink,Paper,0,Pack);Put(root,pack,380,520);
        Put(root,Plate("폴더 열기",19,130,52,Ink,Paper,0,()=>Process.Start("explorer.exe","\""+(Game==null?Here:Path.GetDirectoryName(Game))+"\"")),616,520);
        Put(root,Plate("–",22,40,36,Ink,Paper,0,()=>WindowState=WindowState.Minimized),1016,18);
        Put(root,Plate("✕",17,40,36,Ink,Paper,0,Close),1064,18);
        status=Text("",16,Paper);Put(root,status,48,592);
        if(!Directory.Exists(Path.Combine(Here,"Builds"))) pack.Visibility=Visibility.Collapsed;
        Say(Game==null?"게임 파일을 찾지 못했어요. 런처를 원래 폴더에 다시 넣어 주세요.":"빌드 "+Built().ToString("yyyy.MM.dd HH:mm")+"   ·   함께 하는 친구 모두 같은 빌드여야 접속돼요.");
        play.Opacity=Game==null?.4:1;
        Content=new Viewbox{Child=root};
        MouseLeftButtonDown+=(s,e)=>{if(e.ButtonState==MouseButtonState.Pressed) DragMove();};
        KeyDown+=(s,e)=>{if(e.Key==Key.Enter) Play();if(e.Key==Key.Escape && !busy) Close();};
        Closing+=(s,e)=>{if(busy) {e.Cancel=true;Say("압축이 끝나면 닫을 수 있어요.");}};
        Turn();
        var clock=new DispatcherTimer{Interval=TimeSpan.FromSeconds(7)};clock.Tick+=(s,e)=>Turn();clock.Start();
    }
    static DateTime Built() {
        var code=Path.Combine(Path.GetDirectoryName(Game),"JellyDrift_Data\\Managed\\Assembly-CSharp.dll");
        return File.GetLastWriteTime(File.Exists(code)?code:Game);
    }
    void Say(string s) {status.Text=s;}
    void Turn() {
        var next=views[view%2];var last=views[(view+1)%2];
        next.Source=Picture(new[]{"match.jpg","campaign.jpg","shore.jpg"}[view++%3]);
        next.BeginAnimation(OpacityProperty,new DoubleAnimation(1,TimeSpan.FromSeconds(.9)));last.BeginAnimation(OpacityProperty,new DoubleAnimation(0,TimeSpan.FromSeconds(.9)));
        var drift=new DoubleAnimation(1,1.07,TimeSpan.FromSeconds(9));
        next.RenderTransform.BeginAnimation(ScaleTransform.ScaleXProperty,drift);next.RenderTransform.BeginAnimation(ScaleTransform.ScaleYProperty,drift);
    }
    void Play() {
        if(Game==null || busy) return;
        if(Process.GetProcessesByName("JellyDrift").Length>0) {Say("게임이 이미 켜져 있어요.");return;}
        try {Process.Start(new ProcessStartInfo(Game){WorkingDirectory=Path.GetDirectoryName(Game),UseShellExecute=false});Close();}
        catch(Exception e) {Say("게임을 켜지 못했어요: "+e.Message);}
    }
    // Launcher and game in one archive, for sending to friends.
    static string Archive(Action<double> step) {
        string from=Path.GetDirectoryName(Game),to=Path.Combine(Here,"Builds","JellyDrift_"+Built().ToString("yyyyMMdd_HHmm")+".zip"),part=to+".part";
        var files=Directory.GetFiles(from,"*",SearchOption.AllDirectories).Where(f=>!f.Contains("DoNotShip")).ToArray();
        File.Delete(part);
        using(var zip=ZipFile.Open(part,ZipArchiveMode.Create)) {
            zip.CreateEntryFromFile(Assembly.GetExecutingAssembly().Location,"JellyDrift/JellyDriftLauncher.exe");
            for(int i=0;i<files.Length;i++) {zip.CreateEntryFromFile(files[i],"JellyDrift/Game"+files[i].Substring(from.Length).Replace('\\','/'),CompressionLevel.Optimal);step((i+1.0)/files.Length);}
        }
        File.Delete(to);File.Move(part,to);
        return to;
    }
    async void Pack() {
        if(Game==null || busy) return;
        busy=true;pack.Opacity=play.Opacity=.5;
        try {
            string made=await Task.Run(()=>Archive(t=>Dispatcher.BeginInvoke(new Action(()=>Say("압축하는 중…  "+(int)(t*100)+"%")))));
            await Dispatcher.InvokeAsync(()=>Say("완성: "+Path.GetFileName(made)+"  ("+new FileInfo(made).Length/1000000+" MB)   ·   친구에게 이 파일을 보내 주세요."),DispatcherPriority.Background);
            Process.Start("explorer.exe","/select,\""+made+"\"");
        } catch(Exception e) {Say("압축하지 못했어요: "+e.Message);}
        busy=false;pack.Opacity=play.Opacity=1;
    }
    [STAThread] static void Main(string[] args) {
        if(args.Length>0 && args[0]=="--pack") {Archive(t=>{});return;}
        bool first;
        using(new Mutex(true,"JellyDriftLauncher",out first)) {
            if(!first) return;
            var app=new Application();
            // The pack: scheme is only known once the application exists.
            Face=new FontFamily(new Uri(System.IO.Packaging.PackUriHelper.UriSchemePack+"://application:,,,/"),"./fonts/#Noto Sans KR Black");
            var w=new Launcher();
            if(args.Length>1 && args[0]=="--shot") {
                var wait=new DispatcherTimer{Interval=TimeSpan.FromSeconds(1.6)};
                wait.Tick+=(s,e)=>{
                    var shot=new RenderTargetBitmap(1120,630,96,96,PixelFormats.Pbgra32);shot.Render((Visual)w.Content);
                    var png=new PngBitmapEncoder();png.Frames.Add(BitmapFrame.Create(shot));using(var f=File.Create(args[1])) png.Save(f);
                    app.Shutdown();
                };wait.Start();
            }
            app.Run(w);
        }
    }
}
