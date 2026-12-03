from .report import TabReport
from api.common.appliancerestsession import RestURL

class AuthTab(TabReport):
    def __init__(self,default_view=True):
        super(AuthTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_auth']]
        self.default_view = default_view
        if default_view:
            self.el = self.be.el['gms_auth_authentication']
        else:
            self.el = self.be.el['gms_auth_radius_tacacs']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.AUTHENTICATION
    
    def parseRest(self, rest_data):
        results = []
        if self.default_view:
            for i in ['1', '2', '3']:
                results.append(rest_data['aaa']['auth_method'][i]['name'] if i in list(rest_data['aaa']['auth_method'].keys()) else '')
            results.append(rest_data['aaa']['author']['map-order'])
            results.append(rest_data['aaa']['author']['default-user'])
            results = [results]
        else:
            rest_data.pop('aaa')
            for svr_type in list(rest_data.keys()):
                if 'server' in list(rest_data[svr_type].keys()):
                    svr = rest_data[svr_type]['server']
                    for i in list(svr.keys()):
                        temp = []
                        temp.append(svr_type.upper())
                        temp.append(i)
                        temp.append(svr[i]['address'])
                        temp.append(str(svr[i]['auth-port']))
                        temp.append(svr[i]['auth-type'] if 'auth-type' in list(svr[i].keys()) else '')
                        temp.append(str(svr[i]['timeout']))
                        temp.append(str(svr[i]['retransmit']))
                        temp.append('Yes' if svr[i]['enable'] else 'No')
                        results.append(temp)
        return results
