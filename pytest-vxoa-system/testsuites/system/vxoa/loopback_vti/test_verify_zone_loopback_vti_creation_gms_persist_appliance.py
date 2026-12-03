import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_loopback_vti_creation_gms_persist_appliance
]
class TestVerifyZoneLoopbackVTICreationGMSPersistAppliance(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52950: Zone_vti_004 Verification of Zone association from Orchestrator
    author: ytan
    """
    def init(self):
        self.skip_errors = True

    def test_verify_zone_loopback_vti_creation_gms_persist_appliance(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr2"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])

        self.step.genStep("Use command below to configure VTI interface")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1506')), d_ip=(lab_credentials.get('ip_1507')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")

        self.createLoopbackInterface(self.spsessions[1], interface_name='lo0', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'), zone=1)
        time.sleep(2)
        self.verifyLoopbackInterface(self.spsessions[1], interface_name='lo0', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))

        self.step.genStep("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "WAN_Zone"}})
        time.sleep(10)

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0", interface_type="lan", zone=0)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2886') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genStep("Update zone for the devices on gms")
        self.updateZoneByGMS()

        ret = self.verifyZone(self.spsessions[1], name="vti0", tunnel="bgp_ipsec", zone=1)
        assert_true(ret, "No expected output for vti0 configuration.")

        ret = self.verifyZone(self.spsessions[1], name="lo0", ip=(lab_credentials.get('ip_0013')), zone=2)
        assert_true(ret, "No expected output for lo0 configuration.")

        ret = self.verifyZone(self.spsessions[1], name="lan0", zone=1)
        assert_true(ret, "No expected output for lan0 configuration.")

        ret = self.verifyZone(self.spsessions[1], name="wan0", zone=2)
        assert_true(ret, "No expected output for wan0 configuration.")

        self.step.genStep("Reload appliance")
        self.reboot(index=1)

        time.sleep(10)
        self.step.genStep("Check show interfaces commands on CLI")
        self.verifyLoopbackInterface(self.spsessions[1], interface_name='lo0', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))

        ret = self.verifyZone(self.spsessions[1], name="vti0", tunnel="bgp_ipsec", zone=1)
        assert_true(ret, "No expected output for vti0 configuration.")

        ret = self.verifyZone(self.spsessions[1], name="lo0", ip=(lab_credentials.get('ip_0013')), zone=2)
        assert_true(ret, "No expected output for lo0 configuration.")

        ret = self.verifyZone(self.spsessions[1], name="lan0", zone=1)
        assert_true(ret, "No expected output for lan0 configuration.")

        ret = self.verifyZone(self.spsessions[1], name="wan0", zone=2)
        assert_true(ret, "No expected output for wan0 configuration.")

        data_loopback = {"lo0": {"nmask": 24, "zone": 1, "admin": True, "label": "", "ipaddr": (lab_credentials.get('ip_0013'))}}
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % self.b_ne, data_loopback)
        self.step.genInfo("Update zone for lo0 on gms: %s" % ret)

        self.step.genStep("Reload appliance for loop 2")
        self.reboot(index=1)
        time.sleep(10)
        ret = self.verifyZone(self.spsessions[1], name="lo0", ip=(lab_credentials.get('ip_0013')), zone=1)
        assert_true(ret, "No expected output for lo0 configuration.")

    def updateZoneByGMS(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']

        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)

        for interface in b_deployment['modeIfs']:
            if interface["ifName"] == "lan0":
                interface["applianceIPs"][0]["zone"] = 1

            if interface["ifName"] == "wan0":
                interface["applianceIPs"][0]["zone"] = 2

        ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, b_deployment)
        self.step.genInfo("Update zone for lan0/wan0 on gms: %s" % ret)

        data_loopback = {"lo0": {"nmask": 24, "zone": 2, "admin": True, "label": "", "ipaddr": (lab_credentials.get('ip_0013'))}}
        data_vti = {"vti0": {"nmask": 24, "zone": 1, "admin": True, "label": "", "ipaddr": (lab_credentials.get('ip_2884')), "side": "lan",
                             "tunnel": "bgp_ipsec"}}
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % self.b_ne, data_loopback)
        self.step.genInfo("Update zone for lo0 on gms: %s" % ret)

        ret = postGmsRestSession(GmsRestURL.APPLIANCE_VTI % self.b_ne, data_vti)
        self.step.genInfo("Update zone for vti0 on gms: %s" % ret)

    def tearDown_Case(self):
        try:
            b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)

            for interface in b_deployment['modeIfs']:
                if interface["ifName"] == "lan0":
                    interface["applianceIPs"][0]["zone"] = 0

                if interface["ifName"] == "wan0":
                    interface["applianceIPs"][0]["zone"] = 0

            postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, b_deployment)
            self.addFirewallZoneByRest(zones={})
            self.deleteLoopbackInterface(self.spsessions[1], interface_name='lo0')
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




