import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.loopback_vti_mini,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_verify_traffic
]
class TestVerifyVTIVerifyTraffic(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52924: VTI-13 Verify VTI interface with traffic
    author: ytan
    https://jira.example.com/browse/VXOA-50070
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.tgb = createSpecificTgInfos(['auto6-tgb'], params_match_rule='full')[0]
        self.tgv = createSpecificTgInfos(['auto6-vr2tg'], params_match_rule='full')[0]

    def test_verify_vti_verify_traffic(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr3"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[1]['vr_sess'])

        self.step.genStep("Configure VTI interfaces")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")

        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0")
        self.step.genStep("Check show interfaces commands on CLI")
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2886') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genInfo("Configure VR2 and ECVB with BGP configuration anchored on VTI")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=100, remote_asn=100, via_loopback=False, from_interface="Tunnel1")
        self.configBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), neighbor=(lab_credentials.get('ip_2886')), asn=100, remote_asn=100, vti_interface="vti0")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        num = 0
        for i in range(40):
            output = self.spsessions[1].execute("show bgp neighbors")
            num = 0
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_2884')) in line and (lab_credentials.get('ip_2886')) in line and "Established" in line:
                        num = 1
                        break
            if num == 1:
                break
            else:
                time.sleep(5)
        assert_true(num == 1, "Neighbors not connected")

        self.step.genStep("Check BGP learned route")
        output = self.spsessions[1].execute("show subnet bgp ipv4")
        for i in range(50):
            logging.info("Iteration: %s/50; Interval: 5 seconds" % (i+1))
            output = self.spsessions[1].execute("show subnet bgp ipv4")
            num_next_hop = output.count((lab_credentials.get('ip_2886')))
            if num_next_hop < 5:
                time.sleep(5)
            else:
                break
        assert_true(num_next_hop >= 5)

        self.step.genStep("Send traffic between Tga and Tgb and check traffic")
        self.tgv['tgsess'].execute(("ip route add " + lab_credentials.get('ip_1494') + "/24 via " + lab_credentials.get('ip_1488') + " dev eth1"))
        self.verifyTraffic(is_pass=True)

        #Comment below code because currently it doesn't support loopback vti shutdown.
        # self.tgb["tgsess"].execute("killall ping")
        # self.spsessions[1].execute("active-flows reset-all")
        # time.sleep(5)
        # self.step.genStep("Shut-down Vti0 and Check traffic ")
        # self.spsessions[1].execute("interface vti0 shutdown")
        # self.verifyTraffic(is_pass = False)

        self.tgb["tgsess"].execute("killall ping")
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(5)
        self.step.genStep("Remove Vti0 and Check traffic ")
        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
        self.verifyTraffic(is_pass=False)
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel="bgp_ipsec",
                                   vti_interface="vti0")

        self.tgb["tgsess"].execute("killall ping")
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(5)
        self.step.genStep("No Shut-down Vti0 and Check traffic")
        self.spsessions[1].execute("no interface vti0 shutdown")
        # https://jira.example.com/browse/VXOA-50070
        #self.spsessions[1].execute("no subnet <redacted-ip>/32 segment Default nexthop <redacted-ip> interface vti0")
        #self.spsessions[1].execute("subnet <redacted-ip>/32 segment Default nexthop <redacted-ip> interface vti0")
        time.sleep(2)
        self.verifyTraffic(is_pass=True)

    def verifyTraffic(self, is_pass=True):
        self.spsessions[1].execute("active-flows reset-all")
        self.tgb["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1487') + " &"))
        time.sleep(2)
        find = False
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[(lab_credentials.get('ip_1487')), (lab_credentials.get('ip_1496'))], other_app="yes")
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if "Tx Action" in list(json_data.keys()) and 'bgp_ipsec' in json_data["Tx Action"]:
                        find = True
                        break
            if find or is_pass == False:
                break
            else:
                self.spsessions[1].execute("show active-flows")
                time.sleep(10)

        if is_pass:
            assert_true(find)
        else:
            assert_true(find == False)

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], other_app='yes'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows_get = []
        if len(ips) == 0:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower()]
        else:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower() and sorted([str(x[9]), str(x[16])]) == sorted(ips)]
        details = {}
        for flow in flows:
            details = {}
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            flows_get.append(details)
        return flows_get

    def tearDown_Case(self):
        try:
            self.tgv['tgsess'].execute(("ip route del " + lab_credentials.get('ip_1494') + "/24 via " + lab_credentials.get('ip_1488') + " dev eth1"))
            self.tgb["tgsess"].execute("killall ping")
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=100)
            self.unconfigBGPAppliance(self.spsessions[1])
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            list(map(lambda x: x.close(), self.spsessions))
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
