from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL

class DateTime(ApplianceMgmt):
    def __init__(self):
        super(DateTime, self).__init__(["Administration", "Date/Time"])
        self.els = self.be.el['vxoa_admin_datetime']
    
    def parseDateTimeRest(self, other_app='no'):
        """
        Return the Date/Time rest data as a dict
        """
        ret = {}
        rest_data = applianceGet(RestURL.DATETIME, other_app)
        timezone = rest_data['timeTmp']['zone'].replace('_', ' ')
        timezone = 'UTC' if timezone == 'Etc/UTC' else timezone
        ret['zone'] = timezone
        ret['ntp'] = 'Yes' if rest_data['ntp']['enable'] else 'No'
        ret['server'] = []
        if 'server' in rest_data['ntp']:
            for ip in list(rest_data['ntp']['server']['address'].keys()):
                ret['server'].append([ip, rest_data['ntp']['server']['address'][ip]['version']])
        return ret
