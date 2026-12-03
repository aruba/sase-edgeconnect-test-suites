from .report import TabReport
from api.common.appliancerestsession import RestURL

class NetFlowTab(TabReport):
    """
    Load NetFlow tab from UI
    """
    def __init__(self):
        super(NetFlowTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_netflow']]
        self.el = self.be.el['gms_netflow']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.NETFLOW
    
    def parseRest(self, rest_data):
        """
        Return: lists of NetFlow entries
        """
        ip1 = rest_data['ipaddr1'] if rest_data['ipaddr1'] != '0.0.0.0' else ''
        ip2 = rest_data['ipaddr2'] if rest_data['ipaddr2'] != '0.0.0.0' else ''
        port1 = str(rest_data['port1']) if rest_data['ipaddr1'] != '0.0.0.0' else ''
        port2 = str(rest_data['port2']) if rest_data['ipaddr2'] != '0.0.0.0' else ''
        enable = 'Yes' if rest_data['enable'] else 'No'
        traffic = []
        tc_name = {"if_wan_tx":"Outbound WAN","if_wan_rx":"Inbound WAN","if_lan_tx":"Inbound LAN","if_lan_rx":"Outbound LAN"}
        for t in list(tc_name.keys()):
            if rest_data[t]:
                traffic.append(tc_name[t])
        return [[enable, str(rest_data['active_timeout']), ','.join(sorted(traffic)), ip1, port1, ip2, port2]]
