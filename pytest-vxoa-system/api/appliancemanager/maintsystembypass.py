from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import RestURL,applianceGet

class Systembypass(ApplianceMgmt):
    def __init__(self):
        super(Systembypass, self).__init__(["Maintenance", "System Bypass"])
        self.el = self.be.el['vxoa_maintenance_system_bypass']
    
    def parseSystemRest(self, other_app='no'):
        self.rest1 = applianceGet(RestURL.SCALARS, other_app)
        return self.rest1
