from .report import TabReport

class LoggingTab(TabReport): 
    """
    Load Logging tab from UI
    """
    def __init__(self):
        super(LoggingTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_logging']]
        self.el = self.be.el['gms_logging']
        self.tb(index=self.el['table appliance_name'])
        self.rest = ["logging/config", "logging/remote"]
    
    def parseRest(self, rest_data, flag=None):
        if flag == 'receiver':
            rcvrs_list = []
            receiver = []
            for rcvr in rest_data:
                rcvr_list = []
                rcvr_list.append(rcvr['ip'])
                rcvr_list.append(rcvr['self']['min_severity'])
                rcvr_list.append(rcvr['self']['fac'])
                rcvrs_list.append(rcvr_list)
            rcvrs_list = sorted(rcvrs_list)
            receiver.extend(rcvrs_list[0])
            receiver.extend(rcvrs_list[1])
            return [receiver]
        if flag == 'config':
            config_list = []
            config_list.append(rest_data['min_priority'])
            config_list.append(str(rest_data['threshold_size']/1024/1024))
            config_list.append(str(rest_data['keep_number']))
            config_list.append(rest_data['system'])
            config_list.append(rest_data['auditlog'])
            config_list.append(rest_data['flow'])
            return [config_list]
        else:
            pass

    def parseNeConfig(self, ne_config, flag='config'):
        """
        ne_configs: [[ip1, name1, rest1],[ip2, name2, rest2]]
        Return: [[ip1,name1,value11],[ip1,name1,value12],[ip2,name2,value21],[ip2,name2,value22]]
        """
        results = []
        for config in ne_config:
            results.extend([config[0:1]+x for x in self.parseRest(config[1], flag=flag)])
        return results

