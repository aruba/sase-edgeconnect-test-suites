import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_1213_VXOA_68611_changing_subnetmask_wan_vlan
]

class test_CFD_TE_1213_VXOA_68611_changing_subnetmask_wan_vlan(SystemVxoaVRFTemp,TestCase):
    """
    VXOA_68611: Changing subnet mask of wan(x).vlan interface flaps wan(x)
    and vlan connected fabric tunnels
    Features: CFD TE-1213
    Steps:
    1. Add a vlan interface to wan1 with INET1 label (breakout)
    2. Change the subnet mask of wan1 vlan from /24 to /23
    3. Quickly check the tunnels, we should not see fabric underlay tunnels using INET1 interface bounces (flaps from up - down)
    4. Tunnels should be stable and not flap.

    author: Daneswari
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)

    def init(self):
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.vlan = "200"

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ip = self.tb_para['SP1_wan1_SUBIP'] #'<redacted-ip>'
        self.wanNexthop = self.tb_para['SP1_wan1_nexthop']

        self.gmsrest = GmsRest()
        self.nepk = self.gmsrest.getAppliancesNepk(self.sp1['name'])

    def verify_tunnel_status(self):
        self.step.genStep("Get the tunnel details from Orch and verify status")
        tunnels1 = applianceGetBySp(RestURL.TUNNELS_CONFIG_AND_STATE, self.sp1)
        required_tunnel_up = False
        for tunnel_id, tunnel_name in tunnels1.items():
            if "INET1" in tunnel_name['alias']:
                req_tunnel = tunnel_name['alias']
                self.step.genStep("Tunnel %s is %s" % (req_tunnel, tunnel_name['status']))
                status = tunnel_name['status']
                assert_true("up" in status.lower(), "Tunnel is not up")
                required_tunnel_up = True
        assert_true(required_tunnel_up, "Unable to find INET1 related underlay tunnel to check status if its flapping or not")
        self.step.genInfo("Tunnels are stable and not flapping")

    def test_CFD_TE_1213_VXOA_68611_changing_subnetmask_wan_vlan(self):

        self.init()

        self.createBIO()
        self.applyBIO(BIO="Catchall", sps=[self.sps[0],self.sps[2]])
        time.sleep(90)

        self.step.genStep("Add sub-interface to wan1")
        self.add_sub_interface(self.sp1,'wan1',self.ip)
        time.sleep(120)
        self.verify_tunnel_status()
        self.step.genStep("Change the subnet mask of wan1 vlan from /24 to /23")
        ###change this logic to update mask.
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sp1)
        iface = f'wan1'
        for i in range(0,len(dep_data["modeIfs"])):
            if iface == dep_data["modeIfs"][i]["ifName"]:
                dep_wan_vlan = dep_data["modeIfs"][i]["applianceIPs"][-1]
                dep_wan_vlan["mask"] = 23
                self.step.genStep(f"Deployment data of {iface}.{self.vlan} is {dep_wan_vlan}")
                appliancePostBySp(RestURL.DEPLOYMENT,dep_data, self.sp1)
                self.step.genStep(f"Modified sub iface {iface}.{self.vlan} mask 23")
                break
        self.step.genStep("Get the tunnel details from Orch and verify status after changing subnet mask")
        for i in range(10):
            self.verify_tunnel_status()
            time.sleep(4)

    def add_sub_interface(self,spa, iface, ip):
        '''

        :param spa:
        :param iface: interface name as a string eg. "lan0"
        :param ip:
        :param vlan: string value
        :param mask: integer value
        :param update_dep:{
        zone:
        label:
        fwmode:
        }
        :return:

        Enhancement : Added to pass mask as value in argument
        Enhancement Author: Anil Rao (19th April 2021)
        '''
        update_dep = {
                    "ip": self.ip,
                    "mask": 24,
                    "vlan": self.vlan,
                    "subif": None,
                    "wanNexthop": self.wanNexthop,
                    "wanSide": True,
                    "lanSide": False,
                    "dhcp": False,
                    "harden": 0,
                    "behindNAT": "auto",
                    "label": "6",
                    "maxBW": {
                        "outbound": "20000"
                    },
                    "zone": 0,
                    "comment": "",
                    "vrf": 0,
                    "version": '4'
                }
        self.step.genStep("Add sub interface")
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        for i in range(0,len(dep_data["modeIfs"])):  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_data["modeIfs"][i]["ifName"]:
                dep_data["modeIfs"][i]["applianceIPs"].append(update_dep)
                self.step.genStep("Deployment data to post %s"%dep_data)
                appliancePostBySp(RestURL.DEPLOYMENT,dep_data, spa)
                self.step.genStep("Added sub iface %s with ip %s" % (iface,ip))
                break
        else:
            self.step.genStep("Unable to find the interface %s"%iface)

    def tearDown(self):
        try:
            self.step.genStep(f"Delete Sub-interface WAN1:{self.vlan}")
            self.del_sub_interface(self.sp1, 'wan1', self.ip, vlan=self.vlan)

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)