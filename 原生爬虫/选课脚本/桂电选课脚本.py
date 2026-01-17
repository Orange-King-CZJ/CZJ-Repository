import pygame
import json
import re
import requests
import threading
import csv

def return_url_response(url,data=None,show=0,params=None,headers=None,proxies=None,timeout=10):
    def_headers={
        "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36 Edg/135.0.0.0"
        }
    headers=headers if headers else def_headers
    #本机公网ip
    try:
        if data:
            response=requests.post(url,data=data,headers=headers,proxies=proxies,timeout=timeout)
        else:
            response=requests.get(url,headers=headers,params=params,proxies=proxies,timeout=timeout)
        if response.status_code == 200:
            return response
        else:
            if show:
                print("return_url_response error:response_code is no 200")
            return False
    except:
        if show:
            print("return_url_response error")
        return False

#传入窗口尺寸元组，创造全白窗口，并返回screen
def creat_background(size=(800,600),title="sample"):
    pygame.init()
    screen=pygame.display.set_mode(size)
    pygame.display.set_caption(title)#窗口名称
    screen.fill('white')
    pygame.display.update()
    return screen

#返回semesterId
def return_semesterId(headers_data):
    url=f'https://bkjwtest.guet.edu.cn/course-selection-api/api/v1/student/course-select/{headers_data["studentId"]}/turn/{headers_data["turnId"]}/select'
    response=return_url_response(url,headers=headers_data['headers'],timeout=10)
    if not response:
        return False
    response=response.content.decode(response.encoding)
    return json.loads(response)["data"]["turn"]["semesterAssoc"]

#将含有标头的文件导入，得到headers
def read_headers(file_way):
    with open(file_way,'r',encoding='utf-8') as file:
        row_header=file.read()
    row_header=row_header.split('\n')
    assert len(row_header)%2==0,"failed to read header"
    row_header=zip(row_header[::2],row_header[1::2])
    headers=dict()
    for i,j in row_header:
        if(i[-1]==':'):
            if(i[0]==':'):
                headers[i[1:-1]]=j
            else:
                headers[i[:-1]]=j
        else:
            if(i[0]==':'):
                headers[i[1:]]=j
            else:
                headers[i]=j
    return headers

#输入lessons的json内容，处理并返回
def read_lessons(content):
    a=list()
    for i in content['data']['lessons']:
        a+=[{"lessonName":i['minorCourse']['nameZh'] if i['minorCourse'] else i['course']['nameZh'],
               "courseId":i["course"]["id"],
               'lessonId':i["id"],
               "teachers":' '.join([n['nameZh'] for n in i['teachers']]),
               "time":i["dateTimePlace"]["textZh"],
               "condition":i['nameZh'],
                "limitCount":i["limitCount"]}]
        # a+=[[i["id"],' '.join([n['nameZh'] for n in i['teachers']]),i["dateTimePlace"]["textZh"],i['nameZh']]]
    return a
#返回course下的lessons列表 
def retrun_lessons(headers_data,courseId=26064,pageNo=1):
    origin_data={
      "turnId": headers_data["turnId"],
      "studentId": headers_data["studentId"],
      "semesterId": headers_data["semesterId"],
      "pageNo": pageNo,
      "pageSize": 20,
      "courseId": courseId,
      "courseNameOrCode": "",
      "lessonNameOrCode": "",
      "teacherNameOrCode": "",
      "week": "",
      "grade": "",
      "departmentId": "",
      "majorId": "",
      "adminclassId": "",
      "campusId": "",
      "openDepartmentId": "",
      "courseTypeId": "",
      "coursePropertyId": "",
      "canSelect": 1,
      "_canSelect": "",
      "creditGte": None,
      "creditLte": None,
      "hasCount": None,
      "ids": None,
      "substitutedlessonId": None,
      "courseSubstitutePoolId": None,
      "sortField": "lesson",
      "sortType": "ASC"
    }
    data=json.dumps(origin_data)
    url=f'https://bkjwtest.guet.edu.cn/course-selection-api/api/v1/student/course-select/query-lesson/{headers_data["studentId"]}/{headers_data["turnId"]}'
    response=return_url_response(url,data=data,headers=headers_data["headers"],timeout=10)
    if not response:
        return False
    content=response.content.decode(response.encoding)
    content=json.loads(content)
    if not 'data' in content:
        return False
    content=read_lessons(content)
    return content

#创建单个对话框，并设置选项
class Word_box():
    def __init__(self,screen):
        pygame.font.init()
        self.screen=screen
        self.opt=None
        self.font_size=20

    #设置对话框位置,大小，颜色
    #box_type设置对话框类型，决定是否四周留空
    def set_box(self,position=(0,0),size=(50,50),color=(200,255,255),box_type=0):
        self.position=position
        self.box_size=size
        self.box_type=box_type
        self.color=color
        self.write('blank',size=20)
        
    #刷新对话框和对话
    def blit(self):
        pygame.draw.rect(self.screen,self.color,self.position+self.box_size,width=0)
        size=self.font_size
        if self.line_num:
            i=0
            y=self.y
            while(i<len(self.text)-self.line_num):
                i+=self.line_num
                self.directly_show(self.text[i-self.line_num:i],self.font,(self.x,y))
                y+=size
            self.directly_show(self.text[i:],self.font,(self.x,y))
        else:
            self.directly_show(self.text,self.font,(self.x,self.y))

    #是否被鼠标接触到
    def if_touch(self,mouse_position):
        a=mouse_position[0]-self.position[0]
        b=mouse_position[1]-self.position[1]
        if a>0 and a<self.box_size[0] and b>0 and b<self.box_size[1]:
            return True
        return False
    
    #负责在特定位置输入字句
    def directly_show(self,text,font,position):
        text_surface=font.render(text,True,(0,0,0))
        text_rect=text_surface.get_rect()
        text_rect.left=position[0]
        text_rect.top=position[1]
        self.screen.blit(text_surface,text_rect)

    #设置对话文字和字体大小,默认字体大小是20，修改一次后无需再次修改
    #line_num决定单行字体的最大长度，若为0，无限制
    def write(self,text='',size=None,line_num=-1):
        self.text=text
        if size:
            self.font_size=size
        #每行容纳字体个数(检查英文)
        if line_num==-1:
            self.line_num=self.box_size[0]//self.font_size
            if self.box_type==1:
                self.line_num-=2
        else:
            self.line_num=line_num
        if self.box_type==1:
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

def deal_courses2(content,c,term):
    if "planCourses" in content:
        for course in content["planCourses"]:
            if term in course["suggestTermsText"]:
                c+=[[course['id'],course['nameZh'],str(course["compulsory"]),course["suggestTermsText"]]]
    if "children" in content:
        for i in content['children']:
            c+=[[1,i['typeNameZh'],None,None]]
            deal_courses2(i,c,term)
# 输入courses的json内容，处理并返回
def deal_courses(content):
    c=list()
    term=content['data']['currentTerm']
    for i in content['data']['courseModules']:
        c+=[[1,i['typeNameZh'],None,None]]
        deal_courses2(i,c,term)
    return c

#返回courses列表
def look_for_courses(headers_data):
    url=f'https://bkjwtest.guet.edu.cn/course-selection-api/api/v1/student/course-select/major-plan/{headers_data["turnId"]}/{headers_data["studentId"]}'
    response=return_url_response(url,headers=headers_data['headers'],timeout=10)
    if not response:
        return False
    content=response.content.decode(response.encoding)
    a=json.loads(content)
    with open(r'E:\My_files\python\原生爬虫\选课脚本\456.json','w',encoding='utf-8') as fp:
        json.dump(a,fp)
    return deal_courses(a)

#存储请求头及选课相关数据
class Headers():
    def __init__(self,file_way):
        self.origin_headers=read_headers(file_way)
        self.turnId=False
        self.studentId=False
        self.semesterId=False
        self.error=False
        res=re.search('open-turns/(.*)',self.origin_headers['path'])
        if not res:
            print("解析请求头错误！")
            self.error=True
        else:
            self.studentId=int(res.group(1))
    #查看是否错误
    def if_error(self):
        return self.error
    #改变turnId
    def input_turnId(self,turnId=None):
        if not turnId:
            return self.turnId
        else:
            self.turnId=turnId
    #改变semesterId
    def input_semesterId(self,semesterId=None):
        if not semesterId:
            return self.semesterId
        else:
            self.semesterId=semesterId
    
    #输出查看可选课表的请求头
    def open_turns_headers(self):
        headers1=dict(self.origin_headers)
        return {'headers':headers1,'studentId':self.studentId,"turnId":self.turnId}

    #输出查看课表semesterId的请求头
    def semesterId_headers(self):
        headers1=dict(self.origin_headers)
        headers1['path']=f'/course-selection-api/api/v1/student/course-select/{self.studentId}/turn/{self.turnId}/select'
        headers1['Referer']='https://bkjwtest.guet.edu.cn/course-selection/'
        return {'headers':headers1,'studentId':self.studentId,'turnId':self.turnId}
    
    #处理查看courses的请求头
    def major_plan_headers(self):
        headers1=dict(self.origin_headers)
        headers1['path']=f'/course-selection-api/api/v1/student/course-select/major-plan/{self.turnId}/{self.studentId}'
        headers1['Referer']='https://bkjwtest.guet.edu.cn/course-selection/'
        return {'headers':headers1,'studentId':self.studentId,'turnId':self.turnId}
    
    #处理查看lessons的请求头
    def query_lesson_headers(self):
        headers1=dict(self.origin_headers)
        headers1['path']=f'/course-selection-api/api/v1/student/course-select/query-lesson/{self.studentId}/{self.turnId}'
        headers1['Referer']='https://bkjwtest.guet.edu.cn/course-selection/'
        headers1['method']="POST"
        headers1['Origin']='https://bkjwtest.guet.edu.cn'
        headers1['Content-Type']='application/json'
        return {'headers':headers1,'studentId':self.studentId,'semesterId':self.semesterId,'turnId':self.turnId}
    
    #处理查看已选人数的请求头
    def std_count_headers(self,lessonIds):
        headers1=dict(self.origin_headers)
        lessonIds=[str(i) for i in lessonIds]
        headers1['Referer']='https://bkjwtest.guet.edu.cn/course-selection/'
        headers1['path']=f"/course-selection-api/api/v1/student/course-select/std-count?lessonIds={','.join(lessonIds)}"
        return {"headers":headers1,'lessonIds':lessonIds} 

    #处理查看已选课程的请求头
    def selected_courses_headers(self):
        headers1=dict(self.origin_headers)
        headers1['path']=f'/course-selection-api/api/v1/student/course-select/selected-lessons/{self.turnId}/{self.studentId}'
        headers1['Referer']='https://bkjwtest.guet.edu.cn/course-selection/'
        return {'headers':headers1,'studentId':self.studentId,'turnId':self.turnId}

#控制界面选项
class All_opts():
    def __init__(self,screen):
        self.screen=screen
        self.boxs=list()
        self.courses=None
        self.lessons=None
        self.turns=None
        self.selected_courses=None
        self.page_a=0
        self.page_step=0
        self.wait_t=False##用于线程刷新
        self.want_select=read_json(r'E:\My_files\python\原生爬虫\选课脚本\want_select.json')
        self.state=0
        self.prompt=None
    
    #是否在在等待
    def if_wait(self,wait=-1):
        if wait==-1:
            return self.wait_t
        else:
            self.wait_t=wait
    #输入课程的相关数据
    def input_show(self,turns=None,lessons=None,courses=None,selected_courses=None):
        if turns:
            self.turns=turns
        elif lessons:
            self.lessons=lessons
        elif courses:
            self.courses=courses
        elif selected_courses:
            self.selected_courses=selected_courses

    #加入想要选的课
    def input_want_select(self,lesson):
        if not lesson in self.want_select:
            self.want_select+=[lesson]

    #筛选课程
    def sift_lessons(self,lessons_if_full):
        self.lessons=[i for i in self.lessons if i["limitCount"]>lessons_if_full[i['lessonId']]]
        self.change_state(self.state)

    #根据状态显示选项
    def show_opt(self):
        self.boxs=list()
        if self.state==0:
            self.show_turns()
        elif self.state==1:
            self.show_courses()
        elif self.state==2:
            self.show_lessons()
        elif self.state==5:
            self.show_selected_courses()
        self.show_return()
        self.show_turn_page()
        self.show_page_process()
    
    #创建选项，返回选项
    def creat_opt(self,position,box_size,text,color=(200,255,255),font_size=15,line_num=0,input=True):
        opt=Word_box(self.screen)
        opt.set_box(position=position,size=box_size,color=color)
        opt.write(text=text,size=font_size,line_num=line_num)
        self.boxs+=[opt]
        return opt

    #显示提示prompt
    def show_prompt(self,say):
        opt=Word_box(self.screen)
        opt.set_box(position=(140,200),size=(300,80))
        opt.write(text=say,size=15,line_num=-1)
        self.prompt=opt

    #显示返回按钮
    def show_return(self):
        a=self.creat_opt(position=(650,200),box_size=(100,20),text='return')
        a.set_opt({'class':'return','id':None})

    #显示上下翻页按钮
    def show_turn_page(self):
        a=self.creat_opt(position=(605,430),box_size=(15,30),text='IV',line_num=1)
        a.set_opt({'class':'turn_page','id':1})
        a=self.creat_opt(position=(605,40),box_size=(15,30),text='AI',line_num=1)
        a.set_opt({'class':'turn_page','id':-1})
    
    #显示上下进度条
    def show_page_process(self):
        if self.page_max>0:
            self.creat_opt(position=(605,100),box_size=(10,int(300/self.page_max)*self.page_max),text='',color=(80,80,80))
            self.creat_opt(position=(600,100+self.page_a*int(300/self.page_max)),box_size=(20,(self.page_b-self.page_a)*int(300/self.page_max)),text='',color=(200,200,200))
        # print(500*int(self.page_a/self.page_max))
    #显示turns和select_wanted
    def show_turns(self):
        j=20
        for i in self.turns[self.page_a:self.page_b]:
            a=self.creat_opt(position=(50,j),box_size=(310,30),text=i['name'],font_size=20,line_num=0)
            a.set_opt({'class':'turn','id':i['id']})
            a=self.creat_opt(position=(50,j+40),box_size=(150,20),text=i["endDateTimei"],line_num=0)
            j+=80
        
    #显示courses，selected_courses，select_all,select_want的按钮
    def show_courses(self):
        selected_courseIds=tuple(i['courseId'] for i in self.selected_courses) if self.selected_courses else tuple()
        a=self.creat_opt(position=(650,300),box_size=(150,20),text='select_all')
        a.set_opt({'class':'select_all','id':None})
        a=self.creat_opt(position=(650,250),box_size=(150,20),text='查看已选课程')
        a.set_opt({'class':'look_s_c','show':True})
        a=self.creat_opt(position=(650,350),box_size=(150,20),text='选择待选课程')
        a.set_opt({'class':'select_wanted'})
        j=20
        for i in self.courses[self.page_a:self.page_b]:
            if i[0]!=1:
                if (i[0] in selected_courseIds):
                    a=self.creat_opt(position=(50,j),box_size=(310,20),text=i[1]+'(已选)',color=(144,238,144))
                else:
                    a=self.creat_opt(position=(50,j),box_size=(310,20),text=i[1])
                a.set_opt({'class':'course','courseName':i[1],'id':i[0]})
                a=self.creat_opt(position=(390,j),box_size=(150,20),text=i[2])
            else:
                a=self.creat_opt(position=(50,j),box_size=(500,20),text=i[1],color=(100,100,125))
            j+=40
    
    #显示lessons,if_full
    def show_lessons(self):
        selected_lessonIds=tuple(i['lessonId'] for i in self.selected_courses) if self.selected_courses else tuple()
        wanted_lessonIds=tuple(i['lessonId'] for i in self.want_select) if self.want_select else tuple()
        a=self.creat_opt(position=(650,300),box_size=(150,20),text='if_full')
        a.set_opt({'class':'if_full','id':(i['lessonId'] for i in self.lessons)})
        j=20
        for i in self.lessons[self.page_a:self.page_b]:
            if (i['lessonId'] in selected_lessonIds):
                a=self.creat_opt(position=(50,j),box_size=(170,15),text=i['lessonName']+"(已选)",font_size=10,color=(144,238,144))
                a.set_opt({'class':'lesson',"lesson":i,'select':0})
            elif (i['lessonId'] in wanted_lessonIds):
                a=self.creat_opt(position=(50,j),box_size=(170,15),text=i['lessonName']+"(待选)",font_size=10,color=(255,165,0))
                a.set_opt({'class':'lesson',"lesson":i,'select':1})
            else:
                a=self.creat_opt(position=(50,j),box_size=(170,15),text=i['lessonName'],font_size=10)
                a.set_opt({'class':'lesson',"lesson":i,'select':1})
                # a.set_opt({'class':'lesson',"lessonName":i['lessonName'],'id':i['lessonId'],'limitcount':i["limitCount"],'select':1})
            a=self.creat_opt(position=(250,j),box_size=(150,15),text=i['teachers'],font_size=10)
            a=self.creat_opt(position=(420,j),box_size=(200,15),text=i['time'],font_size=10,line_num=0)
            a=self.creat_opt(position=(50,j+20),box_size=(500,50),text=i['condition'],font_size=10,line_num=75)
            j+=75
    
    #显示已选课程
    def show_selected_courses(self):
        j=20
        for i in self.selected_courses[self.page_a:self.page_b]:
            self.creat_opt(position=(50,j),box_size=(170,15),text=i['courseName'],font_size=10)
            self.creat_opt(position=(250,j),box_size=(150,15),text=i['teachers'],font_size=10)
            self.creat_opt(position=(420,j),box_size=(100,15),text=i['bixiu'],font_size=10,line_num=0)
            self.creat_opt(position=(50,j+20),box_size=(500,50),text=i['condition'],font_size=10,line_num=75)
            j+=75

    #根据传入内容show，以及页码self.page，显示选项
    def show_opt_1(self,show):
        self.boxs=list()
        j=0
        for i in show[self.page_a:self.page_b]:
            a=Word_box(screen)
            a.set_box(position=(50,j),size=(590,20))
            a.write(''.join(i[1:3]),size=15)
            a.set_opt(i)
            self.boxs+=[a]
            j+=40
        a=Word_box(screen)
        a.set_box(position=(650,480),size=(100,20))
        a.write('down',size=15)
        a.set_opt(1)
        self.boxs+=[a]
        a=Word_box(screen)
        a.set_box(position=(650,0),size=(100,20))
        a.write('up',size=15)
        a.set_opt(2)
        self.boxs+=[a]
        # print(123)
    
    #刷新屏幕
    def blit(self):
        if self.prompt!=None:
            self.prompt.blit()
            self.prompt=None
            
        for i in self.boxs:
            i.blit()
        print("all_opts.blit")

    #判断玩家是否做出选择
    def if_opt(self,pos):
        for i in self.boxs:
            if i.if_touch(pos):
                return i.get_opt()
    
    #上下翻页
    def change_page(self,i):
        print('change_page')
        self.page_a+=i*self.page_step
        # print(self.page_a,self.page_b,self.page_max)
        #区分数据数量小于self.page_step的情况
        if self.page_max<self.page_step:
            self.page_a=0
            self.page_b=self.page_max
            return
        else:
            if self.page_a<0:
                self.page_a=0
                self.page_b=self.page_step
            elif self.page_a+self.page_step>self.page_max:
                self.page_b=self.page_max
                self.page_a=self.page_max-self.page_step
            else:
                self.page_b=self.page_a+self.page_step
                
        # print(self.page_a,self.page_b)
        return
    
    #改变状态state
    def change_state(self,state):
        # print('change_state')
        self.state=state
        
        if self.state==1:
            self.page_step=12
            self.page_max=len(self.courses)
        elif self.state==2:
            self.page_step=6
            self.page_max=len(self.lessons)
        elif self.state==0:
            self.page_step=5
            self.page_max=len(self.turns)
        elif self.state==5:
            self.page_step=6
            self.page_max=len(self.selected_courses)
        else:
            print('out of except states!')
            exit(1)
        self.page_a=0
        self.change_page(-1)

    #返回
    def return_state(self):
        if self.state==0:
            return
        self.change_state(self.state%3-1)

#打开读取字符文件并返回json格式的内容
def read_json(file_way):
    with open (file_way,'r',encoding='utf-8') as file:
        content=json.load(file)
    return content

#查看已选择的课程,并将结果以csv写入文件file_way
def look_selected_courses(headers_data):
    url=f'https://bkjwtest.guet.edu.cn/course-selection-api/api/v1/student/course-select/selected-lessons/{headers_data["turnId"]}/{headers_data["studentId"]}'
    response=return_url_response(url,headers=headers_data["headers"])
    if not response:
        return False
    print(response.status_code)
    content=response.content.decode(response.encoding)
    a=json.loads(content)
    c=list()
    for i in a['data']:
        c+=[{"courseName":i["course"]['nameZh'],"courseId":i['course']['id'],'lessonId':i['id'],'teachers':' '.join([j['nameZh'] for j in i["teachers"]]),"bixiu":i["courseProperty"]['nameZh'],'condition':i['nameZh']}]
    return c

#
def predicate_headers(select,headers):
    headers1=dict(headers)
    headers1['method']='POST'
    if select==1:
        headers1['path']='/course-selection-api/api/v1/student/course-select/add-predicate'
    else:
        headers1['path']='/course-selection-api/api/v1/student/course-select/drop-predicate'
    headers1['Content-Type']='application/json'
    headers1['Contenttype']='application/json'
    headers1['Origin']='https://bkjwtest.guet.edu.cn'
    return headers1

# 处理请求头，返回请求头
def response_headers(headers,studentId,data):
    headers1=dict(headers)
    headers1['method']='GET'
    headers1['path']=f'/course-selection-api/api/v1/student/course-select/predicate-response/{studentId}/{data}'
    return headers1

# 发送选课请求,返回选课数据
def get_requests(select,headers,studentId,turnId,lessonId):
    origin_data={
    "studentAssoc":studentId,
    "courseSelectTurnAssoc":turnId,
    "coursePackAssoc": None
    }
    if select:
        origin_data["requestMiddleDtos"]=[{"lessonAssoc": lessonId,"virtualCost":0}]
    else:
        origin_data["lessonAssocs"]=[lessonId]
    data=json.dumps(origin_data)
    url1='https://bkjwtest.guet.edu.cn/course-selection-api/api/v1/student/course-select/add-request'
    url2='https://bkjwtest.guet.edu.cn/course-selection-api/api/v1/student/course-select/drop-request'
    url=url1 if select==1 else url2
    headers=predicate_headers(select,headers)
    #获取到正式选课所发送的载荷数据
    response=return_url_response(url,headers=headers,data=data,timeout=10)
    if not response:
        return False
    new=json.loads(response.text)
    return new['data']

# 正式选课，使用get请求
def get_get(headers,data,studentId):
    headers=response_headers(headers,studentId,data)
    url=f'https://bkjwtest.guet.edu.cn/course-selection-api/api/v1/student/course-select/add-drop-response/{studentId}/{data}'
    response=return_url_response(url,headers=headers,timeout=10)
    if response==None:
        return False
    #有时候会返回布尔值
    elif response==False:
        return {"success":False,"text":None}
    try:
        new=json.loads(response.text)
        if new["data"]['success']==True:
            return {"success":new["data"]['success'],"text":'success'}
        else:
            return {"success":new["data"]['success'],"text":new["data"]['errorMessage']['text']}
    except:
        return {"success":True,"text":'error'}
        
# select为1选课，为0退课，流程：发送选课请求->获取选课数据->正式选课
# 返回包含结果result和失败原因fail_reason的字典,0不失败，1发送请求有误，2不符合选课条件，3人数已满，4无法获取有效回复
def start(select,headers_data,lessonName="无",lessonId=292908):
    headers=headers_data['headers']
    # print(select,headers,headers_data['studentId'],headers_data['turnId'],lessonId)
    data=get_requests(select,headers,studentId=headers_data['studentId'],turnId=headers_data['turnId'],lessonId=lessonId)
    if not data:
        return {"result":False,"fail_reason":1,'describe':f'{lessonName}:{lessonId} 未能获取到请求的数据'}
    result=get_get(headers,data,headers_data['studentId'])
    if not result:
        return {"result":False,"fail_reason":1,'describe':f"{lessonName}:{lessonId} 未能成功选课"}
    #处理偶尔出现的返回布尔值情况
    if result['text']=='None':
        for _ in range(5):
            result=get_get(headers,data,headers_data['studentId'])
            if result['text']!='None':
                break
        else:
            return {"result":False,"fail_reason":4,'describe':'return None'}
    if result['text']=='error':
        return {"result":False,"fail_reason":4,'describe':'无法获取有效回复'}
    if result['success']:
        return {"result":True,"fail_reason":3,'describe':f"{lessonName}:{lessonId} {'选' if select else '退'}课成功"}
    else:
        return {"result":False,
                "fail_reason":3 if result['text']=="教学班人数已满" else 4,
                'describe':f"{lessonName}:{lessonId} fail to {result['text']}"}

#查看选课人数
def return_std_count(headers_data):
    url=f"https://bkjwtest.guet.edu.cn/course-selection-api/api/v1/student/course-select/std-count?lessonIds={','.join([str(i) for i in headers_data['lessonIds']])}"
    res=return_url_response(url,headers=headers_data["headers"])
    if res:
        result=dict()
        res=json.loads(res.content.decode(res.encoding))
        # print(res)
        for i in res['data']:
            result[int(i)]=int(re.search('(.*?)-',res['data'][i]).group(1))
        return result
    else:
        return False
    
#执行选项内容
def execute_opt(opt,send_frequency=500):
    global all_opts,headers
    if opt['class']=='turn_page':
        all_opts.change_page(opt['id'])
    elif opt['class']=='return':
        all_opts.return_state()
    elif opt['class']=='turn':
        headers.input_turnId(opt['id'])##这个要留着
        execute_opt({'class':"look_s_c",'show':False})
        all_opts.if_wait(True)
        while all_opts.if_wait():
            print(all_opts.if_wait())
            t=threading.Thread(target=execute_turn)
            t.start()
            pygame.time.delay(send_frequency)
        all_opts.change_state(1)
    elif opt['class']=='course':
        all_opts.if_wait(True)
        while all_opts.if_wait():
            print(all_opts.if_wait())
            t=threading.Thread(target=execute_course,args=(opt,))
            t.start()
            pygame.time.delay(send_frequency)
        all_opts.change_state(2)
    elif opt['class']=='lesson':
        res=start(opt['select'],lessonName=opt['lesson']['lessonName'],lessonId=opt['lesson']['lessonId'],headers_data=headers.open_turns_headers())
        all_opts.show_prompt(say=res['describe'])
        if res["result"]:#选上，刷新已选课程
            execute_opt({'class':"look_s_c",'show':False})
        else:#没选上，加入待选课程
            all_opts.input_want_select(opt['lesson'])
    elif opt['class']=='if_full':
        res=return_std_count(headers.std_count_headers(opt['id']))
        all_opts.sift_lessons(res)
    elif opt['class']=='look_s_c':
        rest=look_selected_courses(headers.selected_courses_headers())
        if rest:
            all_opts.input_show(selected_courses=rest)
            if opt['show']:
                all_opts.change_state(5)
        else:
            print('fault')
    elif opt['class']=='select_all':
        select_all()
    elif opt['class']=='select_wanted':
        select_wanted()
    all_opts.show_opt()

def select_wanted():
    global all_opts
    lessonIds=[i['lessonId'] for i in all_opts.want_select]
    for i in range(2):
        print(f"\r{i}s have pass",end='')
        res=return_std_count(headers.std_count_headers(lessonIds))
        if res:
            # print(res)
            lessons=[i for i in all_opts.want_select if i['lessonId'] in res and i["limitCount"]>res[i['lessonId']]]
            # print(lessons)
            for l in lessons:
                res2=start(1,lessonName=l['lessonName'],lessonId=l['lessonId'],headers_data=headers.open_turns_headers())
                print(l['lessonName'],l['lessonId'])
                if res2['result']:
                    print(f"选中{l},结束")
                    return
                elif res2['fail_reason']!=3:
                    print(res2)
                    lessonIds.remove(l['lessonId'])
        else:
            print("no res")
            return
        if not lessonIds:
            print("no lesson")
            return
        pygame.time.delay(1000)
            

#将含有若干个字典的列表写入文件file_way
def csv_write2(content,file_way):
    headers=list()
    for i in content[0]:
        headers+=[i]
    with open(file_way,"w",encoding="utf-8",newline="") as fp:
        writer=csv.DictWriter(fp,headers)
        writer.writeheader()
        writer.writerows(content)

def select_all():
    global all_opts
    wait_lessonId=list()
    for i in all_opts.courses:
        if i[0]!=1:
            execute_opt({'class':'course','id':i[0]})
            execute_opt({'class':'if_full','id':(i['lessonId'] for i in all_opts.lessons)})
            for j in all_opts.lessons:
                print(start(1,lessonName=j['lessonName'],lessonId=j['lessonId'],headers_data=headers.open_turns_headers()))
    if wait_lessonId:
        csv_write2(wait_lessonId,r'E:\My_files\python\原生爬虫\选课脚本\lessons.csv')
    all_opts.change_state(1)

def execute_turn():
    global all_opts,headers
    semesterId=return_semesterId(headers.semesterId_headers())
    lock.acquire()
    if semesterId and all_opts.if_wait():
        headers.input_semesterId(semesterId)
        lock.release()
        rest=look_for_courses(headers.major_plan_headers())
        lock.acquire()
        if rest and all_opts.if_wait():
            all_opts.input_show(courses=rest)
            all_opts.if_wait(False)
        lock.release()
    else:
        lock.release()

def execute_course(opt):
    global all_opts,headers
    rest=retrun_lessons(headers.query_lesson_headers(),courseId=opt['id'])
    lock.acquire()
    if rest and all_opts.if_wait():
        all_opts.input_show(lessons=rest)
        all_opts.if_wait(False)
    lock.release()

#解读返回的课表列表
def deal_turnId(content):
    data=list()
    for i in content['data']:
        data+=[{'id':i['id'],'name':i['name'],'endDateTimei':i['openDateTimeRange']["endDateTime"]}]
    return data

#返回课表数据
def return_turnId(headers):
    data=headers.open_turns_headers()
    url=f'https://bkjwtest.guet.edu.cn/course-selection-api/api/v1/student/course-select/open-turns/{data["studentId"]}'
    response=return_url_response(url,headers=data["headers"])
    if not response:
        return False
    response=response.content.decode(response.encoding)
    if not response:
        return False
    return deal_turnId(json.loads(response))

#全局锁
lock = threading.Lock()

#初始化这个类，目的是检测电脑配置
pygame.init()
headers=Headers(r'E:\My_files\python\原生爬虫\选课脚本\224336_headers.txt')
if headers.if_error():
    exit(1)
turns=return_turnId(headers)
if not turns:
    print("headers已失效")
    exit(1)
width=800
high=500
screen=creat_background(size=(width,high))
all_opts=All_opts(screen=screen)
all_opts.input_show(turns=turns)
#启动all_opts
all_opts.change_state(0)
all_opts.show_opt()
running=True
wait_=True
while running:
    screen.fill('white')
    all_opts.blit()
    pygame.display.update()
    #监听屏幕状态
    while wait_:
        pygame.time.delay(300)
        #监听窗口
        for event in pygame.event.get():
            # print(pygame.event.event_name(event.type))
            #退出窗口
            if event.type==pygame.QUIT:
                with open(r'E:\My_files\python\原生爬虫\选课脚本\want_select.json','w',encoding='utf-8') as file:
                    json.dump(all_opts.want_select,file,ensure_ascii=False)
                pygame.quit()
                running=False
                wait_=False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button==1:
                res=all_opts.if_opt(event.pos)
                print(res)
                wait_=False
                if res:
                    execute_opt(res)
                    # print('out')
                    
    wait_=True



