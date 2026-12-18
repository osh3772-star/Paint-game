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
        Backdrop(Lime);
        Headline(L("플레이 기록","Logbook"),"PLAYER   /   "+nick,Lime);
        bool art=ui.Has("box");
        Sheet(68,142,554,487,Navy);
        Sheet(658,142,554,487,Navy);
        // Section headings ride tapes across each panel's top edge; the count is the tape's number.
        if(!Tape(48,118,56,L("대전","Battle")+"   "+logbook.Matches,26,Lime,400))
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
            // Faint stripes on every other row tie each name to its numbers.
            if(art && j%2==0) ui.Rect(84,348+j*32,522,32,new Color(1,1,1,.024f));
            // Each kit carries its class icon, the same one as in the loadout list.
            string icon="icon_k"+k.kind;
            bool iconed=art && ui.Has(icon);
            if(iconed) ui.Art(icon,94,348+j*32+2,28,28);
            ui.Label(iconed?128:96,348+j*32,iconed?466:498,32,L(k.title,k.en),17,Paper,MiddleLeft);
            ui.Label(96,348+j*32,498,32,$"{logbook.wins[i]}   /   {logbook.played[i]}",17,Soft,MiddleRight);
        }
        if(!Tape(638,118,56,L("탐사","Expedition")+"   "+logbook.cleared+" / 6",26,Lagoon,400))
            ui.Label(686,158,486,57,L("탐사","Expedition")+"     "+logbook.cleared+" / 6",26,Lagoon,MiddleLeft);
        ui.Label(686,215,486,45,L("항로 조각  ","Stars  ")+logbook.Stars+" / 18        "+L("부품  ","Parts  ")+logbook.parts,20,Amber,MiddleLeft);
        for(int i=0;i<6;i++) {
            float y=281+i*50;
            if(art && i%2==0) ui.Rect(674,y-2,522,48,new Color(1,1,1,.024f));
            ui.Title(686,y,313,44,(i+1).ToString("00"),15,i<=logbook.cleared?Lagoon:Slate,MiddleLeft,1.4f);
            ui.Label(724,y,280,44,IslandName(i),18,i<=logbook.cleared?Paper:Soft,MiddleLeft);
            if(logbook.grade[i]!=0 && art && ui.Has("star")) {
                ui.Label(890,y,110,44,ClockText(logbook.times[i]),18,Soft,MiddleRight);
                string grade=Rank(logbook.grade[i]);
                // The same graffiti grade badge as the expedition result, small and tilted.
                string badge="rank_"+grade.ToLowerInvariant();
                var mark=ui.Has(badge)?ui.Art(badge,1012,y-6,ui.Wide(badge,54),54):null;
                if(mark) mark.rectTransform.localRotation=Quaternion.Euler(0,0,-6);
                else ui.Title(1010,y-2,52,48,grade,30,grade=="S"?Orchid:grade=="A"?Amber:Lagoon,MiddleCenter,3);
                Icons("star",1078,y+10,24,logbook.stars[i],3,2);
            } else ui.Label(982,y,198,44,logbook.grade[i]==0?"—":$"{Rank(logbook.grade[i])}     {ClockText(logbook.times[i])}     {logbook.stars[i]}/3",18,Soft,MiddleRight);
        }
        optionsLast=1;
        if(Tile(0,1004,56,204,51,L("돌아가기","Back"),19)) action=Back;
        if(saveHealth!="") Footer(SaveMessage());
        else if(pages>1 && !ui.Has("box")) Footer(L("←  →  장비 목록     ESC · B  뒤로","←  →  Kits     ESC · B  Back"));
        else Footer(null,pages>1?L("장비 목록","Kits"):null);
    }
    int journalSheet;
    static string Rank(int n)=>n==3?"S":n==2?"A":"B";
    static string ClockText(int seconds)=>$"{seconds/60:00}:{seconds%60:00}";
}

