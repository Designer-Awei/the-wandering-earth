"""Format the approved native 1080p frames as high quality JPEGs. No overlays or effects."""
from publish import *
revision='BatteryDeck6'
sur='AScout6'
strike='AStorm6'
selections=[
('Battle',sur,'Survey09','舱外交火，右侧橙色菱形指向站外重炮。'),
('Emplacement',sur,'Survey18','从侧面看炮座。靠近后方的橙色扶梯，出现提示时按 E。'),
('Battery',strike,'Charge1','第一波正面迎击。这一轮可以等四架护航机都进入爆区再开火。'),
('Opening',strike,'S1_Ring','第一发命中。舱口上方能看到冲击照明，瞄具中心显示击沉突击舰和四架护航机的合计数。'),
('Side',strike,'Charge2','第二波。24 号舰转向露出动力环时，右上角显示爆区内有五架护航机。'),
('Broadside',strike,'S2_Pressure','命中后动力环脱离，舰桥和舰尾发生连续爆炸。'),
('Breakup',strike,'S2_Tail','松开变焦看全景。这一炮击毁一艘突击舰和五架护航机，还剩一发。'),
('Shield',strike,'S3_Pressure','第三发可以直接打护盾节点。这次三个节点依次过载，接下来要离炮并用随身武器摧毁核心。'),
('Reactor',sur,'After','另一种打法。先用步枪拆盾，第三发直击核心。'),
('Rescue',sur,'Recovery','清空航道后离开炮位，在外部维护舱接回值守员。')]
def build():
    images={};article=[]
    for name,token,label,caption in selections:
        src=B/'Ground/B4/Game'/revision/token
        b=read(src/'battery.json')
        assert all(b['passed'].values())
        path=src/'User/Saved/Screenshots/WindowsEditor'/('Orb_'+label+'.png')
        with path.open('rb')as f:hdr=f.read(24)
        assert int.from_bytes(hdr[16:20],'big')==1920 and int.from_bytes(hdr[20:24],'big')==1080
        images[name]=show(name,path)
        article+=['![{}](Station07/{}.jpg)'.format(caption,name),caption]
    write(D/'Gallery.json',images)
    body=CARD.replace('当前目标类型以右上角的文字为准。','目标类型见右上角。锁定突击舰时，「爆区内护航机」显示当前在爆炸范围内的拦截机数。蓄能和弹体飞行都需要时间，敌机会继续移动，最终以命中时的实际位置为准。')
    body+='\n## 实机画面\n\n这组画面来自主工程的两条试玩路线，使用 UE 5.9 独立游戏模式，按键鼠记录回放。原图为 1920 × 1080，仅转为 JPEG。\n\n'+'\n\n'.join(article)+'\n'
    dest=S/'Docs/Station07.md'
    dest.write_text(body,encoding='utf-8')
if __name__=='__main__':build()
