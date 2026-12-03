from api.appliancemanager.appliancemgmt import ApplianceMgmt

class AlarmDesc(ApplianceMgmt):

    def __init__(self):
        super(AlarmDesc, self).__init__(["Support", "Alarm Description"])
