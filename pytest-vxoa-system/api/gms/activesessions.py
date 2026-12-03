from .report import TabReport
from api.common.appliancerestsession import RestURL
from api.common.gmsrestsession import getGmsRestSession, GmsRestURL
import time

import logging
logger=logging.getLogger(__name__)

class ActiveSessions(TabReport):
    def __init__(self,default_view=True):
        super(ActiveSessions, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_active_sessions']]
        self.default_view = default_view
        if default_view:
            self.el = self.be.el['gms_active_sessions_orchestrator']
            self.d_tb = self.tb(index=self.el['table user'])
            self.rest= GmsRestURL.SESSION_ACTIVESESSIONS
        else:
            self.el = self.be.el['gms_active_sessions_appliance']
            self.tb(index=self.el['table appliance_name'])
            self.rest = RestURL.USERS
            
    def parseOrch(self,rest_data):
        '''
        Return: [[ u'admin', u'web'...]]
        '''
        results=[]
        for i in range(0,len(rest_data)):
            get_time = float(rest_data[i]["login_time"])
            results.append([rest_data[i]["username"],rest_data[i]["type"],rest_data[i]["remote_host"],get_time])
        sort_data =sorted(results, key=lambda results:results[3])
        sort_data.pop()
        for i in sort_data:
            i[3]= time.strftime('%d-%b-%y %H:%M',time.localtime(i[3]))
        results = sort_data
        return results
        
    def parseApp(self,rest_data):
        results = []
        for i in list(rest_data['sessions'].keys()):
            app_time = float(rest_data['sessions'][i]['login_time'])
            results.append([rest_data['sessions'][i]['username'],rest_data['sessions'][i]['port'],rest_data['sessions'][i]['remote_host'],app_time])
        sort_data= sorted(results, key=lambda results:results[3])
        sort_data.pop()
        results = sort_data
        if 'logins' in list(rest_data.keys()):
            for j in list(rest_data['logins'].keys()):
                log_time = float(rest_data['logins'][j]['login_time'])
                results.append([rest_data['logins'][j]['username'],rest_data['logins'][j]['tty'],rest_data['logins'][j]['remote_host'],log_time])
        for i in results:
            i[3]= time.strftime('%d-%b-%y %H:%M',time.localtime(i[3]))
        return results
        
    def parseRest(self, rest):
        if self.default_view:
            return self.parseOrch(rest)
        else:
            return self.parseApp(rest)
        
    
