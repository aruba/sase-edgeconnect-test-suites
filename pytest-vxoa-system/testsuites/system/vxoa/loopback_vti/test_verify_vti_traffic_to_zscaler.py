import pytest
import lab_credentials
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti_zscaler,
    pytest.mark.vti_zscaler,
    pytest.mark.test_verify_vti_traffic_to_zscaler
]
class TestVerifyVTITrafficThroughVTI(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52945: VTI-35 Verify traffic routed from VTI to internet interface (pass-through)
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.vrs = []
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getApplianceByIndex('1'), ApMgmGlobals.getApplianceByIndex('2')]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond8200 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0367')))
        self.beyond8210 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0368')))
        self.version = getApplianceVersion(self.spsessions[1], ret='full')

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.tCli = TunnelsCli()
        deleteTunnel(self.spsessions)

        self.tgs_info = createSpecificTgInfos(['3rd-IPsec-TG2'], params_match_rule='full')
        self.ipsec_tunnel_name = "ipsec_zscaler"
        self.ipsec_tunnel_name2 = "ipsec_appliance"

    def test_verify_vti_traffic_to_zscaler(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep("Create IPSec tunnel to zScaler from ecv1 over wan0 interface")

        self.createPtTunnel(sp_index=0)
        self.step.genInfo("Configure vti on ecv1")
        self.createVTIInterfaceCLI(self.spsessions[0], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel=self.ipsec_tunnel_name,
                                   vti_interface="vti1", interface_type="wan")
        self.verifyVTIInterface(self.spsessions[0], vti_interface="vti1", ip_address=(lab_credentials.get('ip_2884')))

        self.step.genInfo("Create 3rd ipsec tunnel between ecv1 and ecv2")
        self.createIpsecTunnelCLI(self.spsessions[0], tunnel_name=self.ipsec_tunnel_name2,
                                  s_ip=self.tb_para["ecv1-wan1-ip"],
                                  d_ip=self.tb_para["ecv2-wan0-ip"], key=lab_credentials.get('ipsec_psk'))

        self.createVTIInterfaceCLI(self.spsessions[0], local_ip=(lab_credentials.get('ip_2903')), ipsec_tunnel=self.ipsec_tunnel_name2,
                                   vti_interface="vti0")

        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name2, s_ip=self.tb_para["ecv2-wan0-ip"],
                                  d_ip=self.tb_para["ecv1-wan1-ip"], key=lab_credentials.get('ipsec_psk'))

        time.sleep(5)
        self.verifyIpsecTunnelUp(self.spsessions[0], tunnel=self.ipsec_tunnel_name2)
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name2)

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2888')), ipsec_tunnel=self.ipsec_tunnel_name2,
                                   vti_interface="vti0")

        self.step.genInfo(("Configure " + lab_credentials.get('ip_0385') + " route via vti1"))
        json_data = {"prefix": {
            (lab_credentials.get('ip_0385') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                self.tb_para["ecv1-wan0-gw"]: {"interface": {"vti1": {"dir": "ANY", "metric": 50}}}}},
            (lab_credentials.get('ip_2888') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                self.tb_para["rtr1-eth1"]: {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}
        }}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[0])

        json_data = {"prefix": {
            (lab_credentials.get('ip_2903') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_1284')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}
        }}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genStep("Configure BGP on both appliances")
        self.configBGPAppliance(self.spsessions[0], router_id=(lab_credentials.get('ip_2903')), neighbor=(lab_credentials.get('ip_2888')), asn=100,
                                remote_asn=200, vti_interface="vti0")

        self.configBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2888')), neighbor=(lab_credentials.get('ip_2903')), asn=200,
                                remote_asn=100, vti_interface="vti0")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2888')))
        output = ""
        for i in range(60):
            output = self.spsessions[1].execute("show bgp neighbors")
            if "Established" in output:
                break
            else:
                time.sleep(5)
        assert_true((lab_credentials.get('ip_2888')) in output and "Established" in output)

        found = 0
        for i in range(20):
            logging.info("Loop %s:" % (i + 1))
            output = self.spsessions[1].execute("show subnet bgp")
            if (lab_credentials.get('ip_0385')) in output:
                found = 1
                break
            time.sleep(5)

        assert_true(found, (lab_credentials.get('ip_0385') + " not in show subnet bgp"))

        self.step.genStep(("From tgb3 ping to " + lab_credentials.get('ip_0385') + " (to zScaler) and verify the flows."))
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_0385') + " &"))
        self.verifyTrafficWanLan(ips=[self.tb_para["TG2-eth1"], (lab_credentials.get('ip_0385'))],
                                 from_tunnel=self.ipsec_tunnel_name, to_tunnel=self.ipsec_tunnel_name,
                                 lan_tx="", lan_rx="",
                                 sec={}, other_app="no")
        self.step.genInfo("Check routing is expected.")
        self.verifyTrafficRouting(ips=[self.tb_para["TG2-eth1"], (lab_credentials.get('ip_0385'))], lan_routing="HAIRPIN", wan_routing=self.ipsec_tunnel_name, other_app="no")

        self.tgs_info[0]["tgsess"].execute("killall ping")

    def createPtTunnel(self, sp_index=0):
        self.local_ip = self.tb_para['ecv1-wan0-ip']
        self.remote_ip = (lab_credentials.get('ip_2674'))
        self.ike_identifier_remote = (lab_credentials.get('ip_2595'))
        self.ike_preshared_key = lab_credentials.get('ipsec_psk')
        tunnel = {
              self.ipsec_tunnel_name: {
                "alias": self.ipsec_tunnel_name,
                "mode": "ipsec_ip",
                "source": self.local_ip,
                "destination": self.remote_ip,
                "peername": "",
                "admin": "up",
                "max_bw_auto": True,
                "max_bw": 4000,
                "nat_mode": "none",
                "ipsec_enable": True,
                "ipsec": {
                  "security": {
                    "ah": {
                      "algorithm": "sha1"
                    },
                    "esp": {
                      "algorithm": ""
                    }
                  },
                  "lifetime": 360,
                  "lifebytes": 0,
                  "pfs": True,
                  "pfsgroup": "2",
                  "ike_aalg": "sha1",
                  "ike_ealg": "default",
                  "ike_version": 1,
                  "dhgroup": "2",
                  "ike_lifetime": 360,
                  "dpd_delay": 30,
                  "dpd_retry": 5,
                  "id_type": "address",
                  "id_str": self.ike_identifier_remote,
                  "exchange_mode": "main",
                  "ike_id_local": self.ike_identifier_remote,
                  "ike_id_remote": ""
                },
                "ipsec_arc_window": "1024",
                "presharedkey": self.ike_preshared_key
              }
            }
        self.step.genInfo(str(tunnel))
        appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tunnel, self.sps[sp_index])


    def tearDown_Case(self):
        try:
            for i in range(len(self.tgs_info)):
                self.tgs_info[i]["tgsess"].execute("killall ping")

            json_data={}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[0])
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
            self.deleteVTIInterfaceCLI(self.spsessions[0], vti_interface="vti1")
            self.deleteIpsecTunnelCLI(self.spsessions[0], tunnel_name=self.ipsec_tunnel_name)
            self.deleteVTIInterfaceCLI(self.spsessions[0], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[0], tunnel_name=self.ipsec_tunnel_name2)
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name2)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




