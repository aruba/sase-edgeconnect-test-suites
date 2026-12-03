from .report import TabReport

class ConfigurationHistoryTab(TabReport):
    def __init__(self):
        super(ConfigurationHistoryTab, self).__init__()
        self.el = self.be.el['gms_configuration_history']
        self.tl = self.be.el['gms_tree']
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link mtn_cfg_history']]
        self.tb = self.tb(table=self.el['text title'])
    
    def delCfg(self, row=None, quantity=None, interval=1):
        """
        delete the specified row.
        row: Both int and string are accepted. If row=None, it means delete all rows in the table.
        """
        total_entry = len(self.tb.data())
        if total_entry == 0:
            return
        else:    
            if row == None:
                for i in range(total_entry):
                    self.tb.delete(1, quantity, interval)
                    self.be.button(ui_name=self.el['button del'],section=self.el['text del_title']).click(5)
            else:
                self.tb.delete(row, quantity, interval)
                self.be.button(ui_name=self.el['button del'],section=self.el['text del_title']).click(5)
    
    def parseTable(self):
        loc = self.be.icon(attr='comparisonResult').loc
        all_list = []
        attr_left = []
        attr_right = []
        tb_text_left = []
        tb_text_right = []
        table_loc = loc.find_element_by_xpath('./table/tbody')
        for tr in table_loc.find_elements_by_xpath('./tr'):
            left_td = tr.find_element_by_xpath('./td[1]')
            left_attr = left_td.get_attribute('class')
            attr_left.append(left_attr)
            left_text = left_td.text
            tb_text_left.append(left_text)
            
            right_td = tr.find_element_by_xpath('./td[2]')
            right_attr = right_td.get_attribute('class')
            attr_right.append(right_attr)
            right_text = right_td.text
            tb_text_right.append(right_text)
        all_list=[attr_left,attr_right,tb_text_left,tb_text_right]
        return all_list
