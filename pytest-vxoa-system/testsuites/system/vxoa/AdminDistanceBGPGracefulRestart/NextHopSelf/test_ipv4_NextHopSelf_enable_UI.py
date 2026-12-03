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
    pytest.mark.nextENUI,
    pytest.mark.TCOne,
    pytest.mark.next_hop_self,
    pytest.mark.bgpnexthopself_common
]
class Test_ipv4_NextHopSelf_enable_UI(SystemVxoaBGPNextHopSelf, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            (" VR4 ebgp SP1, SP1 learns " + lab_credentials.get('ip_0013') + "/32 from VR4. VR6 ibgp SP1, SP1 neighbor VR4 nexthop self is enabled, so VR6 " + lab_credentials.get('ip_0013') + "/32 nexthop is self.sp1_lan2."))
        # self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )

    def test_ipv4_NextHopSelf_enable_UI(self):

        self.NextHopSelf_VR4_ebgp_VR6_VR7_ibgp()

        self.step.genStep(" Config ebgp between VR4 and SP1 Lan1. ")
        self.config_VR4_SP1Lan1_ebgp()

        self.step.genStep(" Config VR6 ibgp SP1 Lan2. ")
        self.config_VR6_SP1Lan2_ibgp()

        self.step.genStep((" VR4 has static " + lab_credentials.get('ip_0013') + "/32 and redistribute " + lab_credentials.get('ip_0013') + "/32 to SP1. "))
        self.VR4_redistribute_to_SP()

        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0013') + "/32. "))
        self.SP1_has_VR4_route()

        self.step.genStep(" Disable bgp next hop self in SP1.")
        self.ospfc = ['no bgp neighbor %s next-hop-self enable' % self.vra6_g2]
        self.sp1.config_SP_OSPF(self.ospfc)
        val10 = applianceGet(RestURL.BGP_CONFIG_NEIGHBOR_NEIGHBORID % self.vra6_g2)
        self.step.genInfo(json.dumps(val10, indent=4))

        self.count = 0
        while self.count < 2:
            self.step.genStep(" Use UI to Enable bgp next hop self in VR6 ibgp with SP1.")
            if self.version821:
                newdata = {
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
                    #"import_rtes": True
                }
            else:
                newdata = {
                    "as_prepend": 0,
                    "self": self.vra6_g2,
                    "next_hop_self": 'true',
                    "ka": 30,
                    "enable": True,
                    "med": 0,
                    #"in_med": 0,
                    #"import_rtes": True,
                    "type": "Branch",
                    "hold": 90,
                    #"export_map": 4294967295,
                    "loc_pref": 100,
                    "remote_as": 120,
                    "password": ""
                }

            # self.flowthings = Flowlib()
            # val1 = self.flowthings.NextHopSelf_configNeighbor_by_SP(RestURL.BGP_CONFIG_NEIGHBOR_NEIGHBORID % self.vra6_g2, self.sps[0], self.spip1)
            # self.step.genInfo(json.dumps(val1, indent=4))
            val2 = appliancePost(RestURL.BGP_CONFIG_NEIGHBOR_NEIGHBORID % self.vra6_g2, newdata)
            self.step.genInfo(val2)

            val10 = applianceGet(RestURL.BGP_CONFIG_NEIGHBOR_NEIGHBORID % self.vra6_g2)
            self.step.genInfo(json.dumps(val10, indent=4))

            if val10["next_hop_self"] == True:
                self.step.genInfo(" SP1 neighbor VR6 next hop self is enabled. ")
                self.count = 100
                self.step.genInfo(" The self.count : %s " % self.count)
            else:
                self.step.genInfo(" SP1 neighbor VR6 next hop self is NOT enabled. ")
                self.count = self.count + 1
            time.sleep(5)

        if self.count != 100:
            self.step.genInfo(" SP1 neighbor VR6 next hop self is NOT enabled. ")
            raise AssertionError(" SP1 neighbor VR6 next hop self is NOT enabled. ")

        time.sleep(3)

        self.ospfc = [' bgp neighbor %s disable' % self.vra6_g2]
        self.sp1.config_SP_OSPF(self.ospfc)
        time.sleep(3)
        self.ospfc = [' bgp neighbor %s enable' % self.vra6_g2]
        self.sp1.config_SP_OSPF(self.ospfc)
        ibgp_state_changed = 0
        applianceCliToShell(self.spsessions[0])
        for num in range(1, 21):
            ret_ss = self.spsessions[0].execute("sc sh bgp neighbors | grep '%s' | grep Connect | wc -l" % self.vra6_g2)
            if int(ret_ss) == 1:
                ibgp_state_changed = 1
                break
            else:
                time.sleep(10)
        applianceShellToCli(self.spsessions[0])
        self.step.genInfo("ibgp_state_changed: %s" % ibgp_state_changed)

        time.sleep(5)

        self.step.genStep((" Check VR6 has " + lab_credentials.get('ip_0013') + "/32 from SP1, SP1 from VR4 ."))
        count = 0
        while count < 12:
            time.sleep(10)
            self.rtn1 = self.VR6_has_VR4_route()
            self.total = len(self.rtn1)
            for x in range(0, self.total):
                self.long = len(self.rtn1[int(x)])
                self.step.genInfo("LONG: %s" % self.long)
                if self.long != 0:
                    if self.rtn1[int(x)]["Ip"] == self.static1_32:
                        self.step.genInfo(" Found %s in VR6 route table " % self.static1_32)
                        count = 100
                        break
                else:
                    pass
            count = count + 1

        if count != 101:
            self.step.genInfo(" VR6 route table does not have %s" % self.static1_32)
            raise AssertionError(" VR6 route table does not have %s" % self.static1_32)

        self.step.genStep((" Get VR6 " + lab_credentials.get('ip_0013') + "/32 next hop ip adress . "))
        self.cnt = 0
        while self.cnt < 12:
            time.sleep(10)
            self.nexthop = self.VR6_has_VR4_route_nexthop_ip()
            if self.nexthop != self.sp1_lan2:
                self.cnt = self.cnt + 1
            else:
                break

        self.step.genInfo(" =================================== ")
        self.step.genInfo("self.sp1_lan2 : %s " % self.sp1_lan2)
        self.step.genInfo("self.nexthop : %s " % self.nexthop)
        if self.nexthop == self.sp1_lan2:
            self.step.genInfo((" nexthop self is enabled, " + lab_credentials.get('ip_0013') + " nexthop is %s correct.") % self.sp1_lan2)
        else:
            self.step.genInfo((" nexthop self is enabled, " + lab_credentials.get('ip_0013') + " nexthop should be %s ") % self.sp1_lan2)
            raise AssertionError((" nexthop self is enabled, " + lab_credentials.get('ip_0013') + " nexthop should be %s ") % self.sp1_lan2)

    def tearDown(self):

        self.ospfc = ['no bgp neighbor %s ' % self.vra6_g2, 'no bgp neighbor %s ' % self.vra4_g2,
                      'no bgp neighbor %s ' % self.vra2_g2, 'no bgp neighbor %s ' % self.vra5_g3,
                      'no bgp neighbor %s ' % self.vra7_g2, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router bgp 250', ('no ip route ' + lab_credentials.get('ip_0013') + ' 255.255.255.255')]
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc5 = ['config t', 'no router bgp 120']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
