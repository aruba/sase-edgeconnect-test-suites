from .report import TabReport
from api.common.appliancerestsession import RestURL
import re

class SaasoptimizationTab(TabReport):
    def __init__(self,default_view=True):
        super(SaasoptimizationTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_saas_optimization']]
        self.default_view = default_view
        if default_view:
            self.el = self.be.el['gms_saasoptimization_tab']
            self.rest = RestURL.CLOUD_APPLICATIONS_CONFIG
        else:
            self.el = self.be.el['gms_saasoptimization_monitor_tab']
            self.rest= RestURL.CLOUD_APPLICATIONS_MONITOR
            
    def getRttCalcIntRange(self):
        """
        :return: tuple with 2 number. (x, y).
        """
        pattern = ".*(\d+)\D+(\d+)"
        m = re.match(pattern, self.el['text rtt_calc_int_hint'])
        return (int(m.group(1)), int(m.group(2)))
            
    def parseRest(self,rest_data,other_app='no'):
        ret = []
        if self.default_view:
            if rest_data['enable']:
                for app in list(rest_data['application'].keys()):
                    ret.append([rest_data['application'][app]['app_name'],
                            'Yes' if rest_data['application'][app]['client_enabled'] else 'No',
                            'Yes' if rest_data['application'][app]['enabled'] else 'No',
                            str(rest_data['application'][app]['rtt_threshold']),
                            ", ".join(sorted(rest_data['application'][app]['domain'].values()))])
        else:
            for subnet in rest_data['subnets']:
                ret.append([subnet['application'],
                            subnet['subnet'],
                            subnet['ip_addr'],
                            subnet['advertized']])

        return ret
                
            
 
