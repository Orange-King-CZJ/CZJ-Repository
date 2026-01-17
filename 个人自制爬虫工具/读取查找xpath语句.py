from lxml import etree  # 改用lxml解析HTML，替代纯正则

class XPathProduce:
    """
    根据HTML内容和关键词，自动生成关键词所在最精准标签的XPath路径
    核心逻辑：用lxml解析HTML为结构化树，定位关键词所在最内层标签，回溯生成XPath
    """
    def __init__(self):
        self.content = '<html></html>'  # 存储HTML内容
        self.root_elem = None  # lxml解析后的根节点（_Element对象）

    def read(self, file_way: str) -> bool:
        """
        读取HTML文件并解析为lxml根节点对象
        :param file_way: 文件路径
        :return: 读取成功返回True，失败返回False
        """
        try:
            with open(file_way, 'r', encoding='utf-8') as file:
                self.content = file.read().strip()
            # 解析HTML（自动修复不规范标签）
            self.root_elem = etree.HTML(self.content)
            return True
        except FileNotFoundError:
            print(f"错误：文件 {file_way} 不存在")
            return False
        except Exception as e:
            print(f"读取/解析文件失败：{e}")
            return False

    def _get_element_xpath(self, element) -> str:
        """
        递归生成单个元素的XPath路径（带索引，保证唯一性）
        :param element: lxml的Element对象
        :return: 完整XPath字符串
        """
        # 根节点处理
        if element is None or element == self.root_elem:
            return f"/{element.tag}"
        
        parent = element.getparent()
        if parent is None:
            return f"/{element.tag}"
        
        # 统计同级别同标签的节点数量，计算索引（XPath索引从1开始）
        siblings = parent.xpath(f"./{element.tag}")
        index = siblings.index(element) + 1
        
        # 递归拼接父节点的XPath
        parent_xpath = self._get_element_xpath(parent)
        return f"{parent_xpath}/{element.tag}[{index}]"

    def find(self, keyword: str) -> str:
        """
        根据关键词查找对应的最精准标签，并生成XPath路径
        :param keyword: 要查找的关键词（文本）
        :return: 匹配到的最精准标签的XPath，无结果返回空字符串
        """
        if self.root_elem is None:
            print("错误：请先调用read()方法读取HTML文件")
            return ''
        
        # 步骤1：定位所有包含关键词的标签（文本精确匹配，避免模糊匹配的干扰）
        # 优化：用text()精准匹配，而非string(.)（避免匹配祖先节点）
        xpath_query = f"//*[text()='{keyword}']"
        matched_elems = self.root_elem.xpath(xpath_query)
        
        # 兜底：如果精确匹配无结果，再用模糊匹配，并筛选最内层节点
        if not matched_elems:
            xpath_query = f"//*[contains(text(), '{keyword}')]"
            matched_elems = self.root_elem.xpath(xpath_query)
            if not matched_elems:
                print(f"未找到包含关键词「{keyword}」的标签")
                return ''
            # 筛选最内层节点（子节点中无包含该关键词的节点）
            inner_elems = []
            for elem in matched_elems:
                # 检查当前节点的子节点是否包含该关键词
                child_has_keyword = elem.xpath(f".//*[contains(text(), '{keyword}')]")
                if not child_has_keyword:
                    inner_elems.append(elem)
            if inner_elems:
                matched_elems = inner_elems

        # 步骤2：取第一个最精准的节点生成XPath
        first_elem = matched_elems[0]
        full_xpath = self._get_element_xpath(first_elem)
        
        # 步骤3：验证XPath有效性
        verify_elem = self.root_elem.xpath(full_xpath)
        if verify_elem and verify_elem[0] == first_elem:
            print(f"成功生成XPath：{full_xpath}")
            return full_xpath
        else:
            print("生成的XPath验证失败")
            return ''



a=XPathProduce()
a.read(r'E:\My_files\python\功能小程序\ha.html')
print(a.find("112.243.228.40"))
#/html/body[1]/div[3]/div[4]/table[1]/tbody[1]/tr[14]/td[1]

            
            
        
            
                
                

