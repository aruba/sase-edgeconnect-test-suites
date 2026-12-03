from api.appliancemanager.appliancemgmt import ApplianceMgmt

class SupportSupport(ApplianceMgmt):
    def __init__(self):
        super(SupportSupport, self).__init__(["Support", "Technical Support"])
        self.el = self.be.el['vxoa_support_support']
