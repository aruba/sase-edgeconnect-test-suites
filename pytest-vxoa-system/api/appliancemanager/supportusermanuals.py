from api.appliancemanager.appliancemgmt import ApplianceMgmt

class Supportusermanuals(ApplianceMgmt):
    def __init__(self):
        super(Supportusermanuals, self).__init__(["Support", "User Manuals"])
