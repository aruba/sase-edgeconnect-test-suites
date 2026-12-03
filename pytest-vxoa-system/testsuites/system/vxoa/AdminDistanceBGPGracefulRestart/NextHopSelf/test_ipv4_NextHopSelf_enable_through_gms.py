import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time


pytestmark = [
    pytest.mark.throughgms1,
    pytest.mark.TCOne,
    pytest.mark.next_hop_self,
    pytest.mark.bgpnexthopself_common
]
class Test_ipv4_NextHopSelf_enable_Through_GMS(SystemVxoaBGPNextHopSelf, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" SP1 ebgp VR5, ibgp VR2, ibgp VR6, .")
        self.step.genInfo(" Enable next hop self through GMS.")

    def test_ipv4_NextHopSelf_enable_Through_GMS(self):
        self.SP1_configStaticRoute_to_tga1Eth1()
        self.step.genStep(" Enable VR6 next hop self through gms. ")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=3))
        only1 = [x for x in appliances if x['hostName'] in [self.appName]]
        self.step.genInfo(" ========================================================= ")
        self.step.genInfo(json.dumps(only1, indent=4))
        self.appid = [x['nePk'] for x in only1]
        self.step.genInfo(" =================== ")
        self.step.genInfo(self.appid[0])

        self.NextHopSelf_VR5_ebgp_VR6_VR2_ibgp()

        self.step.genStep(" Config ebgp between VR5 and SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp()

        self.step.genStep(" Config VR6 ibgp SP1 Lan2. ")
        self.config_VR6_SP1Lan2_ibgp()

        self.step.genStep(" Config VR2 ibgp SP1 Lan0. ")
        self.config_VR2_SP1Lan0_ibgp()

        if self.version821:
            nhself1 = {
                self.vra2_g2: {
                    "self": self.vra2_g2,
                    "lcl_interface": "any",
                    "rtmap_inbound": "default_rtmap_bgp_inbound_br",
                    "rtmap_outbound": "default_rtmap_bgp_outbound_br",
                    "remote_as": 120,
                    "password": "",
                    "enable": True,
                    "next_hop_self": False,
                    "ka": 30,
                    "hold": 90
                },
                self.vra6_g2: {
                    "self": self.vra6_g2,
                    "lcl_interface": "any",
                    "rtmap_inbound": "default_rtmap_bgp_inbound_br",
                    "rtmap_outbound": "default_rtmap_bgp_outbound_br",
                    "remote_as": 120,
                    "password": "",
                    "enable": True,
                    "next_hop_self": True,
                    "ka": 30,
                    "hold": 90
                },
                self.vra5_g3: {
                    "self": self.vra5_g3,
                    "lcl_interface": "any",
                    "rtmap_inbound": "default_rtmap_bgp_inbound_pe",
                    "rtmap_outbound": "default_rtmap_bgp_outbound_pe",
                    "remote_as": 250,
                    "password": "",
                    "enable": True,
                    "next_hop_self": False,
                    "ka": 30,
                    "hold": 90
                },
            }
        else:
            nhself1 = {
                self.vra2_g2: {
                    "self": self.vra2_g2,
                    "remote_as": 120,
                    "type": "Branch",
                    "import_rtes": "true",
                    "export_map": 4294967295,
                    "password": "",
                    "enable": "true",
                    "loc_pref": 100,
                    "med": 0,
                    "as_prepend": 0,
                    "ka": 30,
                    "hold": 90,
                    "in_med": 0,
                    "next_hop_self": "false"
                },
                self.vra6_g2: {
                    "self": self.vra6_g2,
                    "remote_as": 120,
                    "type": "Branch",
                    "import_rtes": "true",
                    "export_map": 4294967295,
                    "password": "",
                    "enable": "true",
                    "loc_pref": 100,
                    "med": 0,
                    "as_prepend": 0,
                    "ka": 30,
                    "hold": 90,
                    "in_med": 0,
                    "next_hop_self": "true"
                },
                self.vra5_g3: {
                    "self": self.vra5_g3,
                    "remote_as": 250,
                    "type": "PE-router",
                    "import_rtes": "true",
                    "export_map": 4294967295,
                    "password": "",
                    "enable": "true",
                    "loc_pref": 100,
                    "med": 0,
                    "as_prepend": 0,
                    "ka": 30,
                    "hold": 90,
                    "in_med": 0,
                    "next_hop_self": "false"
                }
            }

        postGmsRestSession(GmsRestURL.APPLIANCE_BGP_NEIGHBOR % self.appid[0], nhself1)

        self.out1 = getGmsRestSession(GmsRestURL.APPLIANCE_BGP_NEIGHBOR % self.appid[0])
        self.step.genInfo(" ==============  ===============  ============== ")
        self.step.genInfo(json.dumps(self.out1, indent=4))

        if self.out1[self.vra6_g2]["next_hop_self"] == True:
            self.step.genInfo(" **  **  ** ")
            self.step.genInfo(" SP1 enable VR6 next hop self succeed. ")
        else:
            self.step.genInfo(" SP1 enable VR6 next hop self fail. ")
            raise AssertionError(" SP1 enable VR6 next hop self fail. ")

        self.step.genStep((" VR5 has static " + lab_credentials.get('ip_0017') + "/32 and redistribute " + lab_credentials.get('ip_0017') + "/32 to SP1. "))
        self.VR5_redistribute_to_SP_250()

        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32. "))
        self.SP1_has_VR5_route()

        self.step.genStep((" Check VR6 has " + lab_credentials.get('ip_0017') + "/32 from SP1, SP1 from VR5 ."))
        count = 0
        while count < 12:
            time.sleep(10)
            self.rtn1 = self.VR6_has_VR4_route()
            self.total = len(self.rtn1)
            for x in range(self.total):
                self.long = len(self.rtn1[int(x)])
                self.step.genInfo("LONG: %s" % self.long)
                if self.long != 0:
                    if self.rtn1[int(x)]["Ip"] == self.static2_32:
                        self.step.genInfo(" Found %s in VR6 route table " % self.static2_32)
                        count = 100
                        break
                else:
                    pass
            count = count + 1

        if count != 101:
            self.step.genInfo(" VR6 route table does not have %s" % self.static2_32)
            raise AssertionError(" VR6 route table does not have %s" % self.static2_32)

        self.step.genStep((" Get VR6 " + lab_credentials.get('ip_0017') + "/32 next hop ip adress . "))
        self.cnt = 0
        while self.cnt < 12:
            time.sleep(10)
            self.nexthop = self.VR6_has_VR5_route_nexthop_ip_static2()
            if self.nexthop != self.sp1_lan2:
                self.cnt = self.cnt + 1
            else:
                self.cnt = 100

        self.step.genInfo(" =================================== ")
        self.step.genInfo("self.sp1_lan2 : %s " % self.sp1_lan2)
        self.step.genInfo("self.nexthop : %s " % self.nexthop)
        if self.nexthop == self.sp1_lan2:
            self.step.genInfo((" nexthop self is Disabled, " + lab_credentials.get('ip_0017') + " nexthop is %s correct.") % self.sp1_lan2)
        else:
            self.step.genInfo((" nexthop self is Disabled, " + lab_credentials.get('ip_0017') + " nexthop should be %s ") % self.sp1_lan2)
            raise AssertionError((" nexthop self is Disabled, " + lab_credentials.get('ip_0017') + " nexthop should be %s ") % self.sp1_lan2)

        self.step.genStep(" Check SP1 iBGP VR2 nexthop self Disable config. ")
        nextstatus = self.SP1_VR2_nexthopself_status()
        if nextstatus == "Enabled":
            self.ospfc = ['no bgp neighbor %s next-hop-self enable' % self.vra2_g2]
            self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep((" Check VR2 has " + lab_credentials.get('ip_0017') + "/32 from SP1, SP1 from VR5 ."))
        count = 0
        while count < 12:
            time.sleep(10)
            self.rtn1 = self.VR2_has_VR5_route()
            self.total = len(self.rtn1)
            for x in range(self.total):
                self.long = len(self.rtn1[int(x)])
                self.step.genInfo("LONG: %s" % self.long)
                if self.long != 0:
                    if self.rtn1[int(x)]["Ip"] == self.static2_32:
                        self.step.genInfo(" Found %s in VR2 route table " % self.static2_32)
                        count = 100
                        break
                else:
                    pass
            count = count + 1

        if count != 101:
            self.step.genInfo(" VR2 route table does not have %s" % self.static2_32)
            raise AssertionError(" VR2 route table does not have %s" % self.static2_32)

        self.step.genStep((" Get VR2 " + lab_credentials.get('ip_0017') + "/32 next hop ip adress . "))
        self.cnt = 0
        while self.cnt < 12:
            time.sleep(10)
            self.nexthop = self.VR2_has_VR5_route_nexthop_ip_static2()
            if self.nexthop != self.sp1_lan0:
                self.cnt = self.cnt + 1
            else:
                self.cnt = 100

        self.step.genInfo(" =================================== ")
        self.step.genInfo("self.vra5_g3 : %s " % self.vra5_g3)
        self.step.genInfo("self.nexthop : %s " % self.nexthop)
        if self.nexthop == self.vra5_g3:
            self.step.genInfo((" nexthop self is Disabled, " + lab_credentials.get('ip_0017') + " nexthop is %s correct.") % self.vra5_g3)
        else:
            self.step.genInfo((" nexthop self is Disabled, " + lab_credentials.get('ip_0017') + " nexthop should be %s ") % self.vra5_g3)
            raise AssertionError((" nexthop self is Disabled, " + lab_credentials.get('ip_0017') + " nexthop should be %s ") % self.vra5_g3)

    def tearDown(self):
        self.ospfc = ['no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no bgp neighbor %s ' % self.vra6_g2, 'no bgp neighbor %s ' % self.vra2_g2,
                      'no bgp neighbor %s ' % self.vra5_g3, 'no bgp neighbor %s ' % self.vra4_g2,
                      'no bgp neighbor %s ' % self.vra7_g2, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router bgp 250', ('no ip route ' + lab_credentials.get('ip_0017') + ' 255.255.255.255')]
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc5 = ['config t', 'no router bgp 120']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)

        vrc5 = ['config t', 'no router bgp 120']
        for x in vrc5:
            self.vrs[2]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
