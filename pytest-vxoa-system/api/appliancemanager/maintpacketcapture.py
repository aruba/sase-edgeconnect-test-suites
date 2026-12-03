from api.appliancemanager.appliancemgmt import ApplianceMgmt

class PacketCapture(ApplianceMgmt):
    def __init__(self):
        super(PacketCapture, self).__init__(["Maintenance", "Packet Capture"])
        self.el = self.be.el['vxoa_maintenance_packet_capture']
        self.tb(index=self.el['table hdr_file_name'])
