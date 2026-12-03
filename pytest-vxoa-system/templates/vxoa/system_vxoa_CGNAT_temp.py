import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
import re
import json

class SystemVxoaCGNATTemp(SystemVxoaTemp, unittest.TestCase):
    def init(self):
        pass

    def setUp(self):
        self.base_init()
        self.tCli = TunnelsCli()
        self.spsessions = self.allspsessions
        self.label_ids = self.get_label_id(label_names=[self.drive_data['all_wan_labels'][0], self.drive_data['all_wan_labels'][1]])
        self.ol_tunnels = self.drive_data['ecva1_tunnels']
        self.ol_cc_tunnels = self.drive_data['ecva1_crossconnect_tunnels']
        self.ol_ha_cc_tunnels = self.drive_data['ecva1_ha_crossconnect_tunnels']
        self.hub_appliance = self.drive_data['hub_appliance']
        self.wan0_ip = self.tb_params['SP2_APPIP']
        self.wan1_ip = self.tb_params['SP3_APPIP']
        self.wan2_ip = self.tb_params['SP4_APPIP']
        self.nat_ip = self.tb_params['ecvb1-wan0-public-ip']
        self.nepks = [self.gmsrest.getAppliancesNepk(sp['name']) for sp in self.sps]
        self.HA_appliances = self.drive_data['HA_appliances']
        self.HA_interfaces = self.drive_data['HA_interfaces']
        self.ipsec_udp_port = self.drive_data['ipsec_udp_port'][0]
        self.init()
        self.BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": [self.label_ids[0]], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"]},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

    def verifyAlarms(self, sp=None):
        self.step.genInfo("Verify No duplicate IP alarm generated on orchestrator")
        if sp is None:
            sp = self.sps[0]
        alarm_flag = False
        resp = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_ACTIVE, {"nePks": self.nepks})
        for alarm in resp:
            if 'Interfaces with duplicate IP exists' in alarm['description']:
                alarm_flag = True
                return True
        return False

    def verifyTunnels(self, sp=None, tunnels=None):
        if sp is None:
            sp = self.sps[0]
        if tunnels is None:
            tunnels = self.ol_tunnels
        for tunnel in tunnels:
            tunnel_flag = False
            tunnel_flag = self.tCli.verifyTunnelUp(self.spsessions[0], tunnel, loops=24, interval=20)
            if not tunnel_flag:
                self.step.genInfo("ERROR: tunnel %s did not come up" % tunnel)
                return False
        return True

    def reboot(self, spsession):
        spsession.execute("en")
        spsession.execute("conf t")
        spsession.execute("wr mem")
        spsession.execute("reboot noconfirm")
        session.waitForAppliancesToReboot([spsession])
        self.step.genStep("Wait 60 seconds to reboot" )
        time.sleep(60)
        spsession.close()
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess


