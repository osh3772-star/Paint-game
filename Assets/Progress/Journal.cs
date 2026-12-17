using UnityEngine;
using static UnityEngine.TextAnchor;
public partial class Drift {
    Logbook logbook;
    string bookPath,saveHealth;
    int chosen;
    bool recorded;
    void OpenJournal() {
        bookPath=testing?null:System.IO.Path.Combine(Application.persistentDataPath,"voyages.json");
        logbook=Logbook.Load(bookPath,out saveHealth);
        chosen=Mathf.Min(logbook.cleared,Logbook.Count-1);
    }
    void StoreJournal() {
        if(testing || saveHealth=="newer") return;
        saveHealth=logbook.Write(bookPath)?"":"write";
    }
    string SaveMessage()=>saveHealth switch {
        "newer"=>L("새 버전 기록을 보호하고 있어 이번 진행은 저장되지 않습니다.","Save from a newer version. Saving disabled."),
        "invalid"=>L("진행 기록을 읽지 못했습니다. 기존 파일은 보존됩니다.","Invalid record. A copy of the old file will be kept."),
        "restored"=>L("이전 진행 기록을 복구했습니다.","Restored the previous record."),
        "write"=>L("디스크에 저장할 수 없습니다. 저장 공간을 확인하세요.","Save failed. Check available space."),
        _=>""};
    void Journal() {
        Backdrop(Amber);
        Headline(L("플레이 기록","Logbook"),"PLAYER   /   "+nick,Amber);
        Sheet(68,142,554,487,Navy);
        Sheet(658,142,554,487,Navy,"rivet_panel");
        ui.Label(96,158,498,57,L("대전","Battle")+"     "+logbook.Matches,26,Lime,MiddleLeft);
        ui.Label(96,214,498,45,L($"승 {logbook.won}    패 {logbook.lost}    무 {logbook.tied}",$"W {logbook.won}    L {logbook.lost}    D {logbook.tied}"),20,Paper,MiddleLeft);
        ui.Label(96,254,498,42,L($"격파 {logbook.tags}    다운 {logbook.falls}",$"Tags {logbook.tags}    Downs {logbook.falls}"),17,Soft,MiddleLeft);
        ui.Label(96,310,498,36,L("장비","Kit"),17,Lime,MiddleLeft);
        ui.Label(96,310,498,36,L("승리  /  출전","Wins  /  Games"),17,Lime,MiddleRight);
        int rows=Mathf.Min(8,cfg.kits.Length);
        int pages=Mathf.CeilToInt(cfg.kits.Length/8f);
        journalSheet=Wrap(journalSheet+dir,pages);
        for(int j=0;j<rows;j++) {
            int i=journalSheet*8+j;
            if(i>=cfg.kits.Length) break;
            var k=cfg.kits[i];
            ui.Label(96,348+j*32,498,32,L(k.title,k.en),17,Paper,MiddleLeft);
            ui.Label(96,348+j*32,498,32,$"{logbook.wins[i]}   /   {logbook.played[i]}",17,Soft,MiddleRight);
        }
        ui.Art("medal",556,160,ui.Wide("medal",50),50);
        ui.Art("compass",1146,162,46,46);
        ui.Label(686,158,486,57,L("탐사","Expedition")+"     "+logbook.cleared+" / 6",26,Lagoon,MiddleLeft);
        ui.Label(686,215,486,45,L("항로 조각  ","Stars  ")+logbook.Stars+" / 18        "+L("부품  ","Parts  ")+logbook.parts,20,Amber,MiddleLeft);
        for(int i=0;i<6;i++) {
            float y=281+i*50;
            ui.Label(686,y,313,44,IslandName(i),18,i<=logbook.cleared?Paper:Soft,MiddleLeft);
            string mark="rank_"+Rank(logbook.grade[i]).ToLowerInvariant();
            if(logbook.grade[i]!=0 && ui.Has(mark) && ui.Has("star")) {
                ui.Label(900,y,110,44,ClockText(logbook.times[i]),18,Soft,MiddleRight);
                ui.Art(mark,1018,y+4,ui.Wide(mark,36),36);
                Icons("star",1080,y+10,24,logbook.stars[i],3,2);
            } else ui.Label(982,y,198,44,logbook.grade[i]==0?"—":$"{Rank(logbook.grade[i])}     {ClockText(logbook.times[i])}     {logbook.stars[i]}/3",18,Soft,MiddleRight);
        }
        optionsLast=1;
        if(Tile(0,1004,56,204,51,L("돌아가기","Back"),19)) action=Back;
        Footer(saveHealth!=""?SaveMessage():pages>1?L("←  →  장비 목록     ESC · B  뒤로","←  →  Kits     ESC · B  Back"):null);
    }
    int journalSheet;
    static string Rank(int n)=>n==3?"S":n==2?"A":"B";
    static string ClockText(int seconds)=>$"{seconds/60:00}:{seconds%60:00}";
}

