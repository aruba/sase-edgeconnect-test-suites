from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import RestURL,applianceGet

class AdminCloudPortal(ApplianceMgmt):
    def __init__(self):
        super(AdminCloudPortal, self).__init__(["Administration", "Ecorg Cloud Portal & Orchestrator"])
        self.el = self.be.el['vxoa_admin_cloud_portal']
