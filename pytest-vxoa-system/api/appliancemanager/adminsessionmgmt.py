from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import RestURL,applianceGet

class AdminSessionMgmt(ApplianceMgmt):
    def __init__(self):
        super(AdminSessionMgmt, self).__init__(["Administration", "Session Management"])
        self.el = self.be.el['vxoa_admin_sess_mgmt']

    def getWebconfByRestURL(self, other_app='no'):
        """
        Get the web configuration by access url like this "http://<redacted-ip>/rest/json/webconfig", <redacted-ip> is the ip address of appliance.
        The return value is a list like this: [ses_timeout, max_ses, http_bool, https_bool]
        """
        cfg = applianceGet(RestURL.WEB_CONFIG, other_app)
        return [str(cfg['session_timeout']/60), str(cfg['session_max']), cfg['http']['enable'], cfg['https']['enable']]
        
