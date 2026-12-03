import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.loopback_vti_mini,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_work_with_ipsla
]
class TestVerifyVTIWorkWithIPSLA(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52917: VTI-6: Verify IPSLA working for loopback VTI interface
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)

    def test_verify_vti_work_with_ipsla(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr2"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])
        time.sleep(60)
        #createVTIInterfaceCLI(self, spsession, local_ip="", ipsec_tunnel="", vti_interface=""):
        self.step.genStep("1.Use command below to configure VTI interface")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        time.sleep(40)
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")

        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0")
        time.sleep(20)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2886') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genStep(("Configure loopback1 interface " + lab_credentials.get('ip_2374') + "/24"))
        self.createLoopbackInterface(self.spsessions[1], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        time.sleep(2)
        self.verifyLoopbackInterface(self.spsessions[1], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))

        self.step.genStep("Configure IPSLA to set alarm when virtual interface VTI0 and loopback11 goes down")
        self.configureIPSLA(interface_name="lo1", sp_index=1)
        self.step.genStep("Configure IPSLA to clear alarm when virtual interface VTI0 and loopback11 goes down")

        self.step.genStep("Shut down interface VTI0 and loopback1, check alarm")
        self.spsessions[1].execute("interface lo1 shutdown")
        self.spsessions[1].execute("show interface lo1")
        for i in range(60):
            output = self.spsessions[1].execute('sh alarms outstanding')
            if "An IP SLA monitor is in the Down state" in output:
                break
            else:
                time.sleep(2)
        assert_true(i < 18, "Waiting for long time no IPSLA alarm generated.")

        self.step.genStep("No-Shut down interface VTI0 and loopback11, check alarm")
        self.spsessions[1].execute("no interface lo1 shutdown")
        for i in range(20):
            output = self.spsessions[1].execute('sh alarms outstanding')
            if "An IP SLA monitor is in the Down state" not in output:
                break
            else:
                time.sleep(2)
        assert_true(i < 18, "Waiting for long time IPSLA alarm didn't gone.")

        self.step.genStep("Remove IPSLA and configure with vti interface")
        self.deleteIPSLA(sp_index=1)
        self.configureIPSLA(interface_name="vti0", sp_index=1)
        self.step.genStep("Configure IPSLA to clear alarm when virtual interface VTI0 and loopback11 goes down")

        self.step.genStep("Shut down interface VTI0 and loopback11, check alarm")
        self.spsessions[1].execute("interface vti0 shutdown")
        self.spsessions[1].execute("show interface vti0")
        for i in range(20):
            output = self.spsessions[1].execute('sh alarms outstanding')
            if "An IP SLA monitor is in the Down state" in output:
                break
            else:
                time.sleep(2)
        assert_true(i < 18, "Waiting for long time no IPSLA alarm generated.")

        self.step.genStep("No-Shut down interface VTI0 and loopback11, check alarm")
        self.spsessions[1].execute("no interface vti0 shutdown")
        for i in range(20):
            output = self.spsessions[1].execute('sh alarms outstanding')
            if "An IP SLA monitor is in the Down state" not in output:
                break
            else:
                time.sleep(2)
        assert_true(i < 18, "Waiting for long time IPSLA alarm didn't gone.")

    def configureIPSLA(self, interface_name="", sp_index=1):
        data = {
                  "MGR_port-monitor_2": {
                    "mgrName": "MGR_port-monitor_2",
                    "operation": {
                      "OPR_port-monitor_3": {
                        "type": "port-monitor",
                        "port-name": interface_name
                      }
                    },
                    "upAction": "def-alarm",
                    "downAction": "alarm",
                    "enable": True,
                    "enabeStr": "Yes",
                    "comment": "",
                    "interval": 30,
                    "gms_marked": False
                  }
                }
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, data, self.sps[sp_index])
        self.step.genInfo(ret)

    def deleteIPSLA(self, sp_index=0):
        data = {}
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, data, self.sps[sp_index])
        self.step.genInfo(ret)

    def tearDown_Case(self):
        try:
            self.deleteIPSLA(sp_index = 1)
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            self.deleteLoopbackInterface(self.spsessions[1], interface_name='lo1')
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
