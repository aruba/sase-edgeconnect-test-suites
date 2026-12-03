from .report import TabReport
from api.common.utils import netmaskConvertor
from api.common.appliancerestsession import RestURL

class OptimizationTab(TabReport):
    """
    Load Optimization Policy tab from UI
    """
    def __init__(self):
        super(OptimizationTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_opt_policy']]
        self.el = self.be.el['gms_opt_policy_tab']
        self.rest = RestURL.OPTIMIZATION_MAPS
        
    def parseRest(self, rest):
        results = []
        for map_name in list(rest['data'].keys()):
            map_name_ui = "%s (active)" % map_name if map_name == rest['options']['activeMap'] else map_name
            for rule in list(rest['data'][map_name]['prio'].values()):
                desc = self.parseMatchCriteria(rule['match']['0'])
                netmem_mode = rule['set']['0']['netmem_mode']
                if netmem_mode == 0:
                    netmem_mode_text = 'disabled'
                elif netmem_mode == 1:
                    netmem_mode_text = 'balanced'
                elif netmem_mode == 2:
                    netmem_mode_text = 'minimize latency'
                elif netmem_mode == 3:
                    netmem_mode_text = 'maximize reduction'
                header_ena = 'Yes' if rule['set']['0']['header_ena'] else 'No'
                payload_ena = 'Yes' if rule['set']['0']['payload_ena'] else 'No'
                proxy_type = rule['set']['0']['proxy_type']
                if proxy_type == 'none':
                    accel = 'No'
                    proto = 'none'
                elif proxy_type == 'tcp-only':
                    accel = 'Yes'
                    proto = 'none'
                else:
                    accel = 'Yes'
                    proto = proxy_type
                results.append([map_name_ui, str(rule['self']), desc, netmem_mode_text, header_ena, payload_ena, accel, proto, rule['comment']])
        return results
    
    def getAccelDetailCfg(self):
        """
        Return configuration of current accel details table.
        Return value is a list.
        """
        accel_cfg = []
        for val in [x for x in self.getReportData('optimiz_accel_tbody') if len(x)==2]:
            if val[1] == 'true':
                accel_cfg.append(True)
            elif val[1] == 'false':
                accel_cfg.append(False)
            elif val[1].strip() != '':
                accel_cfg.append(val[1])
        return accel_cfg
            
