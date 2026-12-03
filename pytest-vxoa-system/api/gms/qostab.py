from .report import TabReport
from api.common.utils import netmaskConvertor
from api.common.appliancerestsession import applianceGet, RestURL

class QosTab(TabReport):
    """
    Load QoS Policy tab from UI
    """
    def __init__(self):
        super(QosTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_qos_policy']]
        self.el = self.be.el['gms_qos_policy']
        self.rest = RestURL.QOS_MAPS
        
    def parseRest(self, rest, other_app='no'):
        tc = applianceGet(RestURL.TRAFFIC_CLASS, other_app)
        results = []
        for map_name in list(rest['data'].keys()):
            map_name_ui = "%s (active)" % map_name if map_name == rest['options']['activeMap'] else map_name
            for rule in list(rest['data'][map_name]['prio'].values()):
                desc = self.parseMatchCriteria(rule['match']['0'])
                tc_key = str(rule['set']['0']['traffic_class'])
                tc_text = tc_key if tc[tc_key]['name'] == '' else "%s - %s" % (tc_key, tc[tc_key]['name'])
                lan_qos = rule['set']['0']['lan_qos']
                wan_qos = rule['set']['0']['wan_qos']
                results.append([map_name_ui, str(rule['self']), desc, tc_text, lan_qos, wan_qos, rule['comment']])
        return results
