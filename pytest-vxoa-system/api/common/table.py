import logging, time, random
from api.common.loaduielements import LoadUIElements
from api.common.basicelement import BasicElement
from selenium.webdriver.common.action_chains import ActionChains
logger=logging.getLogger(__name__)

class Table(object):
    def __init__(self,table=None):
        self.ui = LoadUIElements()
        self.be = BasicElement()
        self.table = table
        
    def __call__(self,table=None,index=None,comment=''):
        """
        For table instantiation if the page has multiple tables, and set the index(the value of column is unique) for the table.
        table: Acceptable value: String/WebElement. Defalut value: None
        index: The column name in the table header.
        Return: table instance
        """
        if table:
            logger.info("Init table['%s']." % (table if isinstance(table,str) else comment))
            table_instance = Table(table)
            table_instance(index=index)
            return table_instance
        else:
            logger.info("Set table index as '%s'." % index)
            self.index = index
    
    def __get_table(self):
        return self.be.icon(attr=self.be.el['common_element']['icon grid_canvas'],ui_name=self.table if isinstance(self.table,str) else None,ignore_hidden=True,section=self.table,comment=self.table if isinstance(self.table,str) else 'Table Content')

    @property
    def header(self):
        """
        Return: table header [u'ID', u'Traffic Name', u'Priority', u'Min Bandwidth-%', u'Min Bandwidth-kbps', u'Excess Weighting', u'Max Bandwidth-%', u'Max Bandwidth-kbps', u'Max Wait Time (ms)']
        """
        table_header1 = {}
        table_header2 = []
        header_section = self.be.icon(attr=self.be.el['common_element']['icon header_section'],ui_name=self.table if isinstance(self.table,str) else None,ignore_hidden=True,section=self.table if not isinstance(self.table,str) else None, comment='Table Header Section')
        if self.be.is_element_present(xpath=".//*[contains(@class,'%s')]/div" % self.be.el['common_element']['icon second_level_columns'], locator=header_section.loc):
            header_loc1 = self.be.icon(attr=self.be.el['common_element']['icon second_level_columns'],section=header_section.xpath, comment='Second Header').loc
            for column1 in header_loc1.find_elements_by_xpath("./div"):
                column1.location_once_scrolled_into_view
                column1_text = column1.text.replace('\n', ' ')
                column1_id = column1.get_attribute('id')
                table_header1[column1_id] = column1_text
        tag = ''
        header_loc2 = self.be.icon(attr=self.be.el['common_element']['icon slick_header'],section=header_section.xpath, comment='Main Header').loc
        for column2 in header_loc2.find_elements_by_xpath("./div"):
            column2.location_once_scrolled_into_view
            column2_text = column2.text.replace('\n', ' ')
            column2_id = column2.get_attribute('id')
            if column2_id in list(table_header1.keys()):
                tag = table_header1[column2_id]
            if tag:
                table_header2.append(tag + '-' + column2_text)
            else:
                table_header2.append(column2_text)
        logger.info("Table Header: %s" % table_header2)
        return table_header2
        
    def select(self, row=None, column=None, click=0):
        """
        Select the specified row or cell.
        row: Both int and string are accepted. If row=None, it means target is the active row.
        column: string, the column name in the table header.
        Return: If row is not 'None', return the locator of the row.
                If column is not 'None', return the a dict which include the 'editable' parameter.
        """
        table = self.__get_table()
        if isinstance(row,list):
            self.__selectMultiRows(row, column)
            return None
        if row:
            target_xpath = "/div[contains(@class,'slick-row')][%s]" % (row if isinstance(row,int) else list(map(list, list(zip(*self.data(columns=self.index)))))[0].index(row)+1)
        else:
            target_xpath = "/div[contains(@class,'active')]"
            
        if column is not None:
            target_xpath = "%s/div[%s]" % (target_xpath, column if isinstance(column,int) else self.header.index(column)+1)
        complete_xpath = "%s%s" % (table.xpath[1] if table.xpath else '.', target_xpath)
        logger.info("[Row:%s%s]XPATH: %s" % (row if row else 'Active Row',',Column:%s' % str(column) if column else '',complete_xpath))
        target_loc = self.ui.getLocatorBy('xpath',complete_xpath) if table.xpath else table.loc.find_element_by_xpath(complete_xpath)
        if click is not None:
            target_loc.click()
            time.sleep(click)
            logger.info("[Row:%s%s] is selected." % (row if row else 'Active Row',',Column:%s' % str(column) if column else ''))
        target_loc = self.ui.getLocatorBy('xpath',complete_xpath) if table.xpath else table.loc.find_element_by_xpath(complete_xpath)
        attr = target_loc.get_attribute("class")
        return {'loc':target_loc, 'xpath':('xpath',complete_xpath) if table.xpath else None, 'editable':"editable" in attr, 'selected':"selected" in attr,'active':'active' in attr}
        
    def __selectMultiRows(self,rows,column):
        for i,row in enumerate(rows):
            if i == 1:
                ActionChains(self.ui.driver).key_down('\ue009').perform()
            self.select(row=row,column=column)
        if len(rows)>1:
            ActionChains(self.ui.driver).key_up('\ue009').perform()
    
    def __target(self,cell,ele_type=None,value=None,num=1,comment=None):
        if isinstance(value,list):
            targets = cell.find_elements_by_xpath("./*")
            targets_type = []
            for x in targets:
                if x.tag_name == 'select':
                    targets_type.append(('select',1 if targets_type == [] else list(zip(*targets_type))[0].count('select')+1))
                elif x.tag_name == 'input' and x.get_attribute("type") in ['text','password']:
                    targets_type.append(('inputbox',1 if targets_type == [] else list(zip(*targets_type))[0].count('inputbox')+1))
                elif x.tag_name == 'input' and x.get_attribute("type") == "checkbox":
                    targets_type.append(('checkbox',1 if targets_type == [] else list(zip(*targets_type))[0].count('checkbox')+1))
                else:
                    pass
            settings = list(zip(targets_type,value))
            for i,setting in enumerate(settings):
                new_val = self.__target(cell=cell,ele_type=setting[0][0],num=setting[0][1],value=setting[1],comment=comment)
                if value[i] != new_val:
                    value[i] = new_val
            return value
        
        if ele_type:
            target = self.be.auto_detect(element_type=ele_type,num=num,section=cell,comment=comment)
        elif self.ui.isElementPresent("xpath", ".//input[@type='text' or @type='password' or not(@type)]", 0, cell):
            target = self.be.inputbox(num=num,section=cell,comment=comment)
        elif self.ui.isElementPresent("xpath", ".//select", 0, cell):
            target = self.be.select(num=num,section=cell,comment=comment)
        elif self.ui.isElementPresent("xpath", ".//input[@type='checkbox']", 0, cell):
            target = self.be.checkbox(num=num,section=cell,comment=comment)
        elif self.ui.isElementPresent("xpath", "/descendant::*[./textarea and .//button[.//text()[normalize-space() = 'Close']]]", 0):
            target = self.be.textarea(num=num,section=("xpath","/descendant::*[./textarea and .//button[.//text()[normalize-space() = 'Close']]]"),comment=comment)
        else:
            target = None
        
        if target:
            if value is not None:
                if target.type == 'select':
                    options = target.options
                    value = value if value in options else random.choice(options)
                target.set(value)
                if target.type == 'textarea':
                    self.be.button(ui_name='Close',section=("xpath","/descendant::*[./textarea and .//button[.//text()[normalize-space() = 'Close']]]")).click()
                return value
            else:
                return target.value
            
    def __setMatchCriteria(self, value):
        self.be.wait(60).until(self.be.ec.visibility_of_element_located(('id','policyMatchEditorDiv')))
        div_section = self.be.icon(attr='policyMatchEditorDiv', comment='Match Criteria Dialog')
        mc_text = div_section.loc.find_element_by_class_name('optional')
        expand_link = div_section.loc.find_element_by_xpath('.//a[@class="widget_link"]')
        if expand_link.text == 'Others...' or expand_link.text == 'More Options': expand_link.click()
        ent = {}
        label_maps = {'Geo Location':'Location'}
        select_box = ['ACL','Protocol','DSCP']
        for entry in value.split(','):
            if entry == 'Match Everything': break
            kv = entry.split()
            val = kv.pop()
            key = ' '.join(kv)
            ent[key] = val
        for cb_sec in div_section.loc.find_elements_by_class_name('setContainer'):
            if not cb_sec.is_displayed(): continue
            label = cb_sec.text
            self.be.checkbox(comment=label, section=cb_sec).set(False)
        for cb_sec in div_section.loc.find_elements_by_class_name('setContainer'):
            if not cb_sec.is_displayed(): continue
            label = cb_sec.text
            for key in list(ent.keys()):
                if key.endswith(label) or (label in label_maps and label_maps[label] in key):
                    self.be.checkbox(comment=label, section=cb_sec).set(True)
                    inputs_container = cb_sec.find_element_by_xpath('./parent::div').find_element_by_class_name('inputsContainer')
                    if 'Source:Dest' in inputs_container.text:
                        self.be.checkbox(ui_name='Source:Dest', section=inputs_container).set('Source' in key or 'Dest' in key)
                    if 'Source' in key or 'Dest' in key:
                        self.be.inputbox(ui_name='Source' if 'Source' in key else 'Dest', section=inputs_container).set(ent[key])
                    elif key in select_box:
                        self.be.select(comment=key, section=inputs_container).set(ent[key])
                    else:
                        self.be.inputbox(comment=key, section=inputs_container, ignore_hidden=True).set(ent[key])
                        time.sleep(0.5)
                    mc_text.click()
        results = div_section.loc.find_element_by_id('displayPreviewDiv').text
        self.be.button(ui_name='Save', section=div_section.loc.find_element_by_xpath('./parent::*/parent::*//*[@class="ui-dialog-buttonset"]')).click(0.5)
        return results
        
    def set(self, row=None, value=None):
        """
        Set the whole row or specified cells.
        row: Both int and string are accepted. If row=None, it means target is the active row.
        value: Both list and dict are accepted. 
            - 'list' is used to set the whole row(start from the first cell in the row), 'None' indicate you want to skip some cells. e.g. ['a','b',None,'d'], the third cell is skipped.
            - 'dict' is used to set the specified cells. The key of dict is column name in the table header, the value of dict is the value you want to set in that cell.
                e.g. {'User Name': 'user1','Password': '123456'}, set the 'User Name' column as 'user1', and set the 'Password' column as '123456'.
        """
        if isinstance(value,list):
            for i,val in enumerate(value):
                if val == None: continue
                new_val = self.__target(cell=self.select(row=row, column=i+1)['loc'], value=val, comment="%s,%s" % (row if row else 'Active Row',i+1))
                if val != new_val: value[i] = new_val
                row = None
        elif isinstance(value,dict):
            for key,val in value.items():
                if key == 'Match Criteria':
                    self.select(row=row, column=key, click=1)
                    new_val = self.__setMatchCriteria(val)
                else:
                    new_val = self.__target(cell=self.select(row=row, column=key, click=0.5)['loc'], value=val, comment="%s,%s" % (row if row else 'Active Row',key))
                if val != new_val: value[key] = new_val
                row = None
        return value
        
    def data(self,columns=None,included=True):
        """
        columns: The column name in the table header.
                    Using the list to specify multiple column name. such as: ['column_1', 'column_2']
                If the header has the same column name, please specify the header level(Format: 'header_level-header')
                    E.g. 
                             |     Rising    |    Falling   |
                        Name | Raise | Clear | Raise | Clear|
                        
                        Select 'Name' and 'Falling-Raise' columns via specify the header level: ['Name','Falling-Raise']
        included:
            included=True: Return all columns which are including values of columns parameter.
            included=False: Return all items which are not including values of columns parameter.
        Return: A list like [['xxx','yyy'],['aaa','bbb']]
        """
        table_loc = self.__get_table().loc
        header = self.header
        if self.ui.isElementPresent("xpath", ".//div[contains(@class,'editable')]", 0, table_loc):
            for col in header:
                if len(table_loc.find_elements_by_xpath(".//div[contains(@class,'editable')]/*"))>1:
                    self.select(column=col)
                else:
                    break
        grid_data = []

        if isinstance(columns,str):columns = [columns]
        header_index = list(range(len(header)))
        if columns is not None:
            header_index = [header.index(x) for x in columns]
            if not included:
                header_index = [x for x in range(len(header)) if x not in header_index]
        logger.info('Table Header: %s' % [header[x] for x in header_index])
        
        if self.ui.isElementPresent("xpath", "./child::div[contains(@class,'%s')]" % self.be.el['common_element']['icon slick_row'], 0, table_loc):
            row_loc = table_loc.find_element_by_xpath("./div[contains(@class,'%s')]" % self.be.el['common_element']['icon slick_row'])
            while 1:
                row_loc.location_once_scrolled_into_view
                row_data = []
                cells_loc = row_loc.find_elements_by_xpath("./div") if columns is None else [row_loc.find_element_by_xpath("./div[%s]" % (x+1)) for x in header_index]
                for cell_loc in cells_loc:
                    cell_value = cell_loc.text
                    if "editable" in cell_loc.get_attribute("class"):
                        cell_value = self.__target(cell=cell_loc,comment=header[cells_loc.index(cell_loc)])
                    elif not cell_value:
                        inner_html = cell_loc.get_attribute("innerHTML")
                        if "checkmark-on.png" in inner_html:
                            cell_value = True
                        elif "checkmark-off.png" in inner_html:
                            cell_value = False
                        elif "checkbox" in inner_html:
                            cell_value = self.__target(cell=cell_loc,ele_type="checkbox")
                    row_data.append(cell_value)
                grid_data.append(row_data)
                if self.ui.isElementPresent("xpath", "./following-sibling::div[1]", 0, row_loc):
                    row_loc = row_loc.find_element_by_xpath("./following-sibling::div[1]")
                else:
                    break
        logger.info("Table Data: %s" % grid_data)
        return grid_data
        
    def delete(self, row=None, quantity=None, interval=0):
        """
        delete the specified row.
        row: Both int and string are accepted. If row=None, it means delete all rows in the table.
        """
        del_icon = self.be.el['common_element']['icon delete_icon']
        if row:
            target = row if isinstance(row,list) else [row]
            for i in target:
                self.be.icon(attr=del_icon,section=self.select(row=i, click=None)['xpath'], comment='Delete Icon').click(interval)
        else:
            table = self.__get_table()
            if self.ui.isElementPresent("xpath", ".//div[contains(@class,'%s')]" % del_icon, 0, table.loc):
                times = quantity if quantity else len(table.loc.find_elements_by_xpath(".//div[contains(@class,'%s')]" % del_icon))
                for i in range(times):
                    self.be.icon(attr=del_icon, section=table.loc, comment='Delete Icon').click(interval)
