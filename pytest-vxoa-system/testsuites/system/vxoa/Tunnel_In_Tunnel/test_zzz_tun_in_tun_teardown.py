import pytest
from templates.vxoa.system_vxoa_tunnel_in_tunnel_temp import *

pytestmark = [
    pytest.mark.systemtest_zzz_tun_in_tun_teardown,
    pytest.mark.tunnel_in_tunnel
]
class systemtest_zzz_tun_in_tun_teardown(SystemVxoaTunnelInTunnelTemp, TestCase):
    """
    Tunnel in Tunnel teardown
    Description:create configure ipsec tunnel between edge VR's and add vti configuration to verify tunnel in tunnel basic functionality.
    Supported Version: <redacted-ip>+
    Category/group:security
    Feature:tunnel in tunnel
    author: shankar

    steps:
        1.remove and delete overlay
        2. delete BGP and vti config in ecva1 and ecvb1
        3. delete passthrough tunnels in ecva1 and ecvb1
        4. delete vpn and all other protocol configuration in VR1,VR7,VR9,VR8,VR3
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO14-TGA1", "SQA-AUTO14-TGB1"]
        self.sp_names = ["SQA-AUTO14-ECVA1","SQA-AUTO14-ECVB1"]
        self.vr_names = ["SQA-AUTO14-VR1","SQA-AUTO14-VR3","SQA-AUTO14-VR7","SQA-AUTO14-VR8","SQA-AUTO14-VR9"]
        self.tunnel_name=["To_vyosVR7_IPSEC","IPsec_to_VR7","TEST_VR8"]
        self.default_vrf="Default"


    def test_zzz_tun_in_tun_teardown(self):
        self.tunnel_data={"SQA-AUTO14-ECVA1":[{"name":self.tunnel_name[0],"src":self.tb_para["ECVA1-WAN0"],"dst":self.tb_para["VR7-ETH1"]}],
                          "SQA-AUTO14-ECVB1":[{"name":self.tunnel_name[2],"src":self.tb_para["ECVB1-WAN0"],"dst":self.tb_para["VR8-ETH1"]}]
                          }

        self.bgp_data={"SQA-AUTO14-ECVA1":{"rtr_id":self.drive_data["ecva_rtr_id"][0],"asn":"10","nbr":[{"ip":self.tb_para["VR1-ETH1"],"asn":"1000","interface":"wan0"},{"ip":self.drive_data["vr7_vti_ip"][0],"asn":"9000","interface":"vti10"}]},
                       "SQA-AUTO14-ECVB1":{"rtr_id":self.drive_data["ecvb_rtr_id"][0],"asn":"20","nbr":[{"ip":self.tb_para["VR3-ETH1"],"asn":"3000","interface":"wan0"},{"ip":self.drive_data["vr8_vti_ip"][0],"asn":"9000","interface":"vti10"}]}
                       }
        self.step.genStep("delete bgp config on all appliances")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.bgp_cleanup(self.bgp_data)
        self.deletevti()
        self.delete_passthrough_tunnel(self.tunnel_data)
        self.vr_config_clean()

    def tearDown(self):
        try:
            #self.tearDown_Case()
            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs)
            self.step.genStep("Reset flows in appliances")
            for sp in self.spsessions:
                sp.execute("active-flows reset-all")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)