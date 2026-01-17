import pygame
import json

class Fight():
    """战斗"""
    def __int__(self,enemy,executer):
        """
        初始化战斗场景

        :param enemy: 敌人
        :param executer: 执行者
        :param fild:战斗场地
        """
        self.enemy=enemy
        self.executer=executer
        self.executer.limit=True
        self.executer.allow=[3]#只允许战斗
    def fight(self,attack):
        self.enemy[0]-=attack
        if(self.enemy[0])<0:
            self.executer.limit=False
            return True
        
class Player:
    """主角"""
    def __init__(self,porty=None,bag=None):
        """
        初始化主角数值
        
        :param porty: 属性
        :param bag: 背包
        """
        if porty!=None and bag!=None:
            self.porty=porty
            self.bag=bag
        else:
            self.porty={"hp":100,"power":20,"wisdom":20}#初始属性
            self.bag=[{"type":"weapon","name":"拳头","attack":0.1},
                      {"type":"weapon","name":"九世灭阳剑","attack":66,"endure":1}]
    def change_proty(self,change):
        #改变属性
        for i,j in change.items():
            self.porty[i]+=j
            
    def add_object(self,obj):
        self.bag.append(obj)

    def delete_object(self,obj):
        self.bag.remove(obj)
    
class Executer:
    def __init__(self,surface):
        self.surface=surface#执行对象
        self.limit=False#是否被限制执行
        self.allow=list()#被允许执行的类型
        
    def execute_opt(self,opt):
        #如果被限制执行且不在可执行类型中
        if self.limit is True and opt['type'] not in self.allow:
            return
        if(opt['type']==0):
            self.surface.show(opt['code'],False)
        print(opt)
    



#创建单个对话框，并设置选项
class Word_box:
    def __init__(self,screen,box_type=False):
        """
        在单个surface内管理对话框
        :param self: None
        :param screen: pygame.surface.Surface
        :param box_type: 是否左右上留空一个字体大小宽度
        """
        pygame.font.init()
        self.screen=screen
        self.texts=list()#输出文本
        self.opt=None
        self.box_type=box_type
        self.font_size=15
        self.set_box()
        self.set_text("")

    #box_type设置对话框类型，决定是否四周留空
    def set_box(self,position=(0,0),size=(50,50),color=(200,255,255)):
        """
        设置对话框位置,大小，颜色
        
        :param self: None
        :param position: 对话框左上角位置
        :param size: 对话框大小
        :param color: 对话框背景颜色
        """
        self.position=position
        self.box_size=size
        self.color=color
        
    #刷新对话框和对话
    def blit(self):
        #绘制矩形,rect为四个元素的元组，width为线条宽度，0为实心
        pygame.draw.rect(self.screen,self.color,self.position+self.box_size,width=0)
        for i in range(len(self.texts)):
            self.directly_show(self.texts[i],self.font,(self.x,self.y+i*self.font_size))

    #负责在特定位置输入字句
    def directly_show(self,text,font,position):
        text_surface=font.render(text,True,(0,0,0))
        text_rect=text_surface.get_rect()
        text_rect.left=position[0]
        text_rect.top=position[1]
        self.screen.blit(text_surface,text_rect)
    
    #是否被鼠标接触到
    def if_touch(self,mouse_position):
        a=mouse_position[0]-self.position[0]
        b=mouse_position[1]-self.position[1]
        if a>0 and a<self.box_size[0] and b>0 and b<self.box_size[1]:
            return True
        return False
    
    @staticmethod
    def _is_english_char(char):
        """判断单个字符是否为英文合法字符"""
        # 英文字母（大小写）、空格、英文标点、换行符、制表符都算合法
        return (
        char.isascii()# 确保是ASCII字符（排除中文/日文等）
        and (char.isalpha()# 英文字母
        or char in ' .,!?;:()[]"\'-\n\t'# 常见英文标点/空白符
        or char.isspace())# 其他空白符
        )

    def set_text(self,text='',font_size=None,char_per_line=False):
        """
        设置对话文字和字体大小,同时构建输出的每一行文本
        
        :param self: None
        :param text: 对话框输出文字
        :param font_size: 字体大小，初始默认20，保留后续修改
        :param char_per_line: 每行容纳的字体最大数(汉字大小)
        """
        self.texts=list()
        if font_size:
            self.font_size=font_size
        #每行容纳字体个数(检查英文)
        if (char_per_line is False):
            char_per_line=self.box_size[0]//self.font_size
            if self.box_type is True:
                char_per_line-=2
        if(char_per_line<1):
            char_per_line=1
        char_per_line*=2 #统一单位（汉字=2）
        # 文本自动分行核心逻辑
        head = 0  # 每行起始索引
        char_count = 0  # 当前行已占字符宽度（汉字=2，英文=1）
        for tail, char in enumerate(text):
            if(char=='\n'):
                self.texts.append(text[head:tail])
                head = tail+1
                char_count = 0
                continue
            # 累加字符宽度：英文1单位，中文2单位
            char_count += 1 if self._is_english_char(char) else 2
            # 达到行宽限制时分行
            if char_count >= char_per_line:
                self.texts.append(text[head:tail])
                head = tail
                char_count = 1 if self._is_english_char(char) else 2
        # 添加最后一行文本
        if head < len(text):
            self.texts.append(text[head:])
        #是否留空
        if self.box_type:
            self.x=self.position[0]+self.font_size
            self.y=self.position[1]+self.font_size
        else:
            self.x=self.position[0]
            self.y=self.position[1]
        self.font=pygame.font.SysFont("SimHei",self.font_size)
        
    #设置该对话框的选项内容
    def set_opt(self,opt):
        self.opt=opt
    #输出选项属性
    def get_opt(self):
        return self.opt

class Sureface_base_in_word_box:
    def __init__(self,file_path):
        self.code_max=0#未分配的最大编号
        self.boxs=list()
        self.boxs_temporary=list()
        self.screen=self.read_file_create_surface(file_path)#创建界面
        executer=Executer(self)#执行者
        running=True
        wait_=True
        while running:
            self.screen.fill('white')
            self.boxs_blit()
            # print(123)
            pygame.display.update()
            # 监听屏幕状态（重构内层循环逻辑）
            wait_ = True
            while wait_:
                pygame.time.delay(200)
                #监听窗口
                for event in pygame.event.get():
                    # print(pygame.event.event_name(event.type))
                    #退出窗口
                    if event.type==pygame.QUIT:
                        running=False
                        wait_=False
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button==1:
                        res=self.if_opt(event.pos)
                        print(res)
                        if res:
                            executer.execute_opt(res)
                            wait_=False
        pygame.quit()

    def read_file_create_surface(self,file_path):
        with open(file_path,'r',encoding='utf-8') as file:
            data=json.load(file)
        screen=self._create_background(data["screen_size"])
        for box_data in data["word_boxs"]:
            new_box=Word_box(screen,box_data[0])
            new_box.set_box(box_data[1],box_data[2])
            new_box.set_text(box_data[3],font_size=box_data[4])
            box_data[5]["code"]=self.code_max#自动为对话框分配编号
            self.code_max+=1
            new_box.set_opt(box_data[5])
            self.boxs.append([new_box,box_data[6]])
        return screen
    
    def if_opt(self,mpos):
        for box in self.boxs:
            if box[0].if_touch(mpos) and box[1] is True:
                return box[0].get_opt()

    def show(self,code,show):
        self.boxs[code][1]=show

    #临时添加
    def add_temporary(self,box):
        self.boxs_temporary.append(box)

    def delete_temporary(self):
        self.boxs_temporary=list()
        
    def boxs_blit(self):
        for box in self.boxs+self.boxs_temporary:
            if box[1] is True:
                box[0].blit()

    @staticmethod
    def _create_background(size=(800,600),title="sample"):
        pygame.init()
        screen=pygame.display.set_mode(size)#创建窗口
        pygame.display.set_caption(title)#窗口名称
        screen.fill('white')
        pygame.display.update()
        return screen
    
    
surface=Sureface_base_in_word_box(r"E:\My_files\python\功能小程序\界面数据.json")

