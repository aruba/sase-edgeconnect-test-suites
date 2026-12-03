from api.appliancemanager.appliancemgmt import ApplianceMgmt
import logging
import time
logger=logging.getLogger(__name__)


class Policy(ApplianceMgmt):
    def __init__(self, menuchain):
        super(Policy, self).__init__(menuchain)
        time.sleep(3)
        self.ens = self.be.el['vxoa_conf_policy']
    
    def addMap(self, map_name):
        """
        Add a new map.
        """
        self.be.button(ui_name=self.ens['button add_map']).click(2)
        self.be.inputbox(ui_name=self.ens['inputbox map_name'], ignore_hidden=True).set(map_name)
        self.be.button(ui_name=self.ens['button add']).click(1)
        
    def renameMap(self, map_name):
        """
        Rename the current map.
        """
        self.be.button(ui_name=self.ens['button rename_map']).click(1)
        self.be.inputbox(ui_name=self.ens['inputbox map_name'], ignore_hidden=True).set(map_name)
        self.be.button(ui_name=self.ens['button rename_apply']).click(1)
        
    def delMap(self):
        """
        Delete a map.
        """
        self.be.button(ui_name=self.ens['button del_map']).click(1)
        self.be.button(ui_name=self.ens['button delete']).click(1)
        
    def getLineNum(self, priority):
        """
        Get the line number of rule which has the priority.
        The number of line 1 is 0.
        """
        rules = self.tb.data()
        i = 0
        for rule in rules:
            if rule[0] == str(priority):
                return i
            else:
                i += 1
    @property
    def cols_index(self):
        """
        Get the columns index of headers of the policy talbe.
        """
        headers = self.tb.header
        cols_index = {}
        for index, value in enumerate(headers):
            cols_index.update({value:index})
        return cols_index
        
    @property
    def activeLineNum(self):
        """
        Get the line number of active rule. 
        """
        prio = self.ui.getLocatorBy('xpath', '//div[@class="grid-canvas"]/div[contains(@class,"active")]/div')
        value = prio.text
        if value == '':
            prio_ipt = prio.find_element_by_tag_name('input')
            value = prio_ipt.get_attribute('value')
        return self.getLineNum(value)
        
    def delAllRules(self):
        """
        Delete all rules except the default one.
        """
        rule_num = len(self.tb.data())
        if rule_num != 1:
            while  rule_num != 1:
                self.be.icon(attr=self.ens['icon del_rule']).click()
                rule_num -= 1
    
    def delAllMaps(self):
        """
        Delete all maps except the active map.
        """
        slt_map = self.be.select(ui_name=self.ens['select select_map'])
        ckb_active = self.be.checkbox(ui_name=self.ens['checkbox active_map'])
        maps = slt_map.options
        for m in maps:
            slt_map.set(m)
            if ckb_active.value == False:
                self.delMap()
                
    def getRulesNum(self):
        """
        Get number of Total entries and Max entries
        return: {"total": number, "max": number}
        """
        total = self.be.icon(attr=self.ens['icon total']).text
        max = self.be.icon(attr=self.ens['icon max']).text
        return {"total": int(total), "max": int(max)}
    
    @property   
    def activeMap(self):
        """
        Get the active map name
        Return: active map name
        """
        return self.be.icon(attr=self.ens['icon active_map']).text
        
    def checkFieldsStatus(self, enabled, disabled):
        """
        Verify the status of table fields are right. The status may be enabled or disabled.
        enabled: a list like [0,1,2].
        disabled: a list like [3,7]
        All status are right, return True, otherwise, return False.
        """
        active_entry = self.ui.getLocatorBy('xpath', '//div[@class="grid-canvas"]/div[contains(@class,"active")]')
        status = [[enabled, True], [disabled, False]]
        for group in status:
            for i in group[0]:
                i += 1
                div_loc = active_entry.find_element_by_xpath('div[%s]' % i)
                class_attr = div_loc.get_attribute('class')
                logging.debug('Class attr is %s' % class_attr) 
                if ('disabled' in class_attr) == group[1]:
                    logging.info('The status of element %s is wrong.]' % div_loc.text)
                    return False
        return True
    
    def getColumnSelectOptions(self, column_name):
        """
        Get 'select' element options for specific table column
        column_name: column name
        return: a list of options
        """
        self.tb.select(column=column_name)
        return self.be.select(comment=column_name, section=self.be.icon(attr=self.ens['icon grid']).loc).options
        
    def restoreMap(self):
        """
        Restore map settings
        """
        sel_map = self.be.select(ui_name=self.ens['select select_map'])
        active_map = self.be.checkbox(ui_name=self.ens['checkbox active_map'])
        def_map = self.ens['text def_map_name']
        if def_map not in sel_map.options:
            self.addMap(def_map)
        sel_map.set(def_map)
        active_map.set(True)
        self.delAllRules()
        self.delAllMaps()
        self.be.button(ui_name=self.ens['button apply']).click()
        self.waitWaitingDialogInvisiable()
        
    def parseMatchCriteria(self, rule):
        match = []
        criteria = [['acl','ACL',['']],
                    ['either_dns','Domain',['']],
                    ['src_dns','Source Domain',['']],
                    ['dst_dns','Dest Domain',['']],
                    ['either_service','Address Map',['']],
                    ['src_service','Source Address Map',['']],
                    ['dst_service','Dest Address Map',['']],
                    ['either_geo','Location',['']],
                    ['src_geo','Source Location',['']],
                    ['dst_geo','Dest Location',['']],
                    ['application','Application',['any']],
                    ['app_group', 'Application Group', ['any']],
                    ['protocol','Protocol',['']],
                    ['dscp','DSCP',['any']],
                    ['vlan','Interface',['any','any.any']],
                    ['src_ip','Source IP/Subnet',['any','0.0.0.0/0','::/0']],
                    ['dst_ip','Dest IP/Subnet',['any','0.0.0.0/0','::/0']],
                    ['either_port','Port',['0']],
                    ['src_port','Source Port',['0']],
                    ['dst_port','Destination Port',['0']],
                    ['tbehavior','Traffic Behavior',['']]]
        for crt in criteria:
            if crt[0] in rule and rule[crt[0]] not in crt[2]:
                match.append("%s %s" % (crt[1], rule[crt[0]]))
            if 'matchstr' in rule:
                for mat in rule['matchstr'].split(','):
                    matchstrs = mat.split(':')
                    if matchstrs[0] == crt[0]:
                        match.append("%s %s" % (crt[1], matchstrs[1]))
        if not match:
            desc = 'Match Everything'
        else:
            desc = ',  '.join(match)
        return desc
