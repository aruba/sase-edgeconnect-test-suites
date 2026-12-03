from .report import TabReport
from api.common.appliancerestsession import RestURL

class InterfaceTab(TabReport):
    """
    Load interface tab from UI
    """
    def __init__(self):
        super(InterfaceTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_interfaces']]
        self.el = self.be.el['gms_interfaces']
        self.rest = RestURL.NETWORK_INTERFACES
    
    def parseRest(self, rest_data):
        results = []
        for info in rest_data['ifInfo']:
            status = 'Up' if info['oper'] == True else 'Down'
            ip_mask = info['ipv4'] + '/' + str(info['ipv4mask']) if info['ipv4'] != '' and str(info['ipv4mask']) != '' else ''
            public_ip = info['publicIp'] if 'publicIp' in info else ''
            dhcp = 'Yes' if info['ipv4dhcp'] else 'No'
            speed = info['speed'].strip() if info['speed'] != '' else 'N/A'
            duplex = info['duplex'].strip() if info['duplex'] != '' else 'N/A'
            results.append([str(info['ifname']), status, ip_mask, public_ip, dhcp, speed, duplex, str(info['mtu']), info['mac']])
        return results
