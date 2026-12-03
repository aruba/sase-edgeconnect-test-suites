import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_vti_creation_persist_lan
]
class TestVerifyZoneVTICreationPersistLan(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52947: Zone_vti_001 Verify assignment of Zones to LAN VTI interfaces and config is persistent across reboot
    author: ytan
    """
    def init(self):
        pass

    def test_verify_zone_vti_creation_persist_lan(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr8"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.step.genStep("Configure VR8")
        self.config_vr8(self.vrs[0]['vr_sess'])

        self.step.genStep("Use command below to configure VTI interface")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1506')), d_ip=(lab_credentials.get('ip_1507')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")

        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "LAN_Zone2"}})

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2897')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0", interface_type="lan", zone=1)

        self.step.genStep("Check show interfaces commands on CLI")
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2897')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2898') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        ret = self.verifyZone(self.spsessions[1], name="vti0", tunnel="bgp_ipsec", zone=1)
        assert_true(ret, "No expected output for zone configuration.")

        self.step.genStep("Reload appliance")
        self.reboot(index=1)

        time.sleep(10)
        self.step.genStep("Check show interfaces commands on CLI")
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2897')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2898') + " -c 5"), timeout=10)

        ret = self.verifyZone(self.spsessions[1], name="vti0", tunnel="bgp_ipsec", zone=1)
        assert_true(ret, "No expect output for zone configuration after rebooted.")

        self.step.genStep("Change vti from zone 1 to zone 2 and verify it successful.")
        self.createVTIInterfaceRestAPI(self.sps[1], local_ip=(lab_credentials.get('ip_2897')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0", interface_type="lan", zone=2)
        time.sleep(2)
        ret = self.verifyZone(self.spsessions[1], name="vti0", tunnel="bgp_ipsec", zone=2)
        assert_true(ret, "No expected output for zone configuration.")

        self.step.genStep("Reload appliance for loop 2")
        self.reboot(index=1)

        time.sleep(10)
        self.step.genStep("Check show interfaces commands on CLI")
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2897')))

        ret = self.verifyZone(self.spsessions[1], name="vti0", tunnel="bgp_ipsec", zone=2)
        assert_true(ret, "No expect output for zone configuration after rebooted for 2nd times.")

    def tearDown_Case(self):
        try:
            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




