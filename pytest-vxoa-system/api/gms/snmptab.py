from .report import TabReport
from api.common.appliancerestsession import RestURL

class SNMPTab(TabReport):
    """
    Load SNMP tab from UI
    """
    def __init__(self):
        super(SNMPTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_snmp']]
        self.el = self.be.el['gms_snmp']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.SNMP
    
    def parseRest(self, rest_data):
        receivers = []
        if 'trapsink' in rest_data:
            for ip in rest_data['trapsink']['sink']:
                v = 'v1' if rest_data['trapsink']['sink'][ip]['type'] == 'trap-v1' else 'v2c'
                en = 'true' if rest_data['trapsink']['sink'][ip]['enable'] else 'false'
                receivers.append("%s, %s, %s" % (ip, v, en))
        agent = 'Yes' if rest_data['auto_launch'] else 'No'
        traps = 'Yes' if rest_data['traps']['enable'] else 'No'
        v1_v2 = 'Yes' if rest_data['access']['rocommunity'] else 'No'
        users = [x for x in list(rest_data['v3']['users'].values()) if x['enable']]
        v3usr = ', '.join(sorted([x['self'] for x in users]))
        return [[agent,traps,v1_v2,v3usr] + sorted(receivers)]
