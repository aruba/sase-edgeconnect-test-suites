from .report import TabReport
from api.common.appliancerestsession import RestURL

class UsersTab(TabReport):
    def __init__(self):
        super(UsersTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_users']]
        self.el = self.be.el['gms_users']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.USERS
    
    def parseRest(self, rest_data):
        results = []
        buildin_users = ['apache', 'ntp', 'pcap', 'sshd', 'root', 'nobody', 'spsadmin', 'enableuser', 'vsftpd', 'statsd']
        for name in list(rest_data['users'].keys()):
            if name in buildin_users: continue
            group = 'admin' if rest_data['users'][name]['gid'] == 0 else 'monitor'
            enable = 'Yes' if rest_data['users'][name]['enable'] else 'No'
            results.append([name, group, enable])
        return results
