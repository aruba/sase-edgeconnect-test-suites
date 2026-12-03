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
    pytest.mark.nextHAOne,
    pytest.mark.next_hop_self_ha,
    pytest.mark.bgpnexthopself_ha_common,
    pytest.mark.bgpnexthopself_ha_common,
    pytest.mark.skip()
]
class Test_ipv4_NextHopSelf_enable_HA(SystemVxoaBGPNextHopSelf_HA, TestCase):
    """
    Reason For Disable:-
    Disabled because BGP Session between VR and appliance is not supported over VRRP
    Detailed info can be found on the JIRA - VXOA-72571
    
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            " SP1 has ebgp with VR2, ibgp with VR1, SP1 give routes to VR1 with next hop self enabled, VR1 has the route with correct next hop. ")
        self.step.genInfo(
            " SP2 vrrp with SP1, SP1 is matster, interface down, VR1 ibgp with SP2 establish, SP2 give routes to VR1 with next hop pself enabled, VR1 has the route with correct next hop.")

    def test_ipv4_NextHopSelf_enable_HA(self):
        self.configVRRP()
        self.NextHopSelf_VR2_ebgp_VR1_ibgp_VR3_ebgp()

        self.step.genStep(" Config ebgp between VR2 and SP1 Wan2. ")
        self.config_VR2_SP1Wan2_ebgp()

        self.step.genStep(" Config VR1 ibgp SP1 Lan0. ")
        self.config_VR1_SP1Lan0_SP2Lan0_ibgp()

        self.step.genStep(" Enable SP1 iBGP VR1 nexthop self Enable config. ")
        nextstatus = self.SP1_VR1_nexthopself_status()
        if nextstatus == "Disabled":
            self.ospfc = ['bgp neighbor %s next-hop-self enable' % self.vra1_g1]
            self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Enable SP2 iBGP VR1 nexthop self Enable config. ")
        self.ospfc = ['bgp neighbor %s next-hop-self enable' % self.vra1_g1]
        self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Config VR3 ebgp with SP2 Wan2. ")
        self.config_VR3_SP2Wan2_ebgp()

        self.step.genStep(" VR2 redistribute connect to SP1. ")
        self.VR2_redistribute_to_SP1_250()

        self.step.genStep(" VR3 redistribute connect to SP2. ")
        self.VR3_redistribute_to_SP2_350()

        # self.step.genStep(" Check SP1 has <redacted-ip>/24. ")
        # self.SP1_has_VR2_route()

        # self.step.genStep(" Check SP2 has <redacted-ip>/24. ")
        # self.SP2_has_VR3_route()

        self.step.genStep(" Check VR1 has %s from SP1." % self.vra2g2_with_zero)
        count = 0
        while count < 12:
            time.sleep(10)
            vrc1 = ['show ip bgp']
            for x in vrc1:
                out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            out2 = out1.split('\n')
            out3 = out2[7::]
            self.step.genInfo(json.dumps(out3, indent=4))

            for x in out3:
                m = re.search(r'%s' % self.vra2g2_with_zero, x)
                if m != None:
                    self.step.genInfo(" Found %s in VR1 route table " % self.vra2g2_with_zero)
                    count = 100
                    break
            count = count + 1

        if count != 101:
            self.step.genInfo(" VR1 route table does not have %s" % self.vra2g2_with_zero)
            raise AssertionError(" VR1 route table does not have %s" % self.vra2g2_with_zero)

        self.step.genStep(" Check VR1 %s next hop is SP1 %s." % (self.vra2g2_with_zero, self.sp1_lan0))
        count = 0
        while count < 12:
            time.sleep(10)
            vrc1 = ['show ip bgp']
            for x in vrc1:
                out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            out2 = out1.split('\n')
            out3 = out2[7::]
            self.step.genInfo(json.dumps(out3, indent=4))

            for x in out3:
                m = re.search(r'%s' % self.vra2g2_with_zero, x)
                if m != None:
                    self.step.genInfo(" Found %s in VR1 route table with correct nexthop %s. " % (
                    self.vra2g2_with_zero, self.sp1_lan0))
                    count = 100
                    break
            count = count + 1

        if count != 101:
            self.step.genInfo(" VR1 route table has %s, but wrong next hop." % self.vra2g2_with_zero)
            raise AssertionError(" VR1 route table has %s, but wrong next hop." % self.vra2g2_with_zero)

        self.step.genStep(" Admin down vrrp Master SP1 Lan0. ")
        self.r1 = self.spsessions[0].execute("interface lan0 shutdown")
        self.step.genInfo(self.r1)
        time.sleep(10)

        self.step.genStep(" Check SP2 lan0 ibgp establishment. ")
        bgpup = self.sp2.ChkBGPState(self.vra1_g1)
        if bgpup == 1:
            self.step.genInfo(' == SP2 lan0 ibgp with VRA1 is UP.')
        else:
            self.step.genInfo('== SP2 lan0 ibgp with VRA1 is NOT up. ==')
            assert_equal(bgpup, '1')

        self.step.genStep(" Check VR1 has %s from SP2." % self.vra3g2_with_zero)
        count = 0
        while count < 12:
            time.sleep(10)
            self.rtn1 = self.VR1_has_VR3_route()
            self.total = len(self.rtn1)
            for x in range(self.total):
                self.long = len(self.rtn1[int(x)])
                self.step.genInfo("LONG: %s" % self.long)
                if self.long != 0:
                    if self.rtn1[int(x)]["Ip"] == self.vra3g2_with_zero:
                        self.step.genInfo(" Found %s in VR1 route table " % self.vra3g2_with_zero)
                        count = 100

                        break
                else:
                    pass
            count = count + 1

        if count != 101:
            self.step.genInfo(" VR1 route table does not have %s" % self.vra3g2_with_zero)
            raise AssertionError(" VR1 route table does not have %s" % self.vra3g2_with_zero)

        self.step.genStep(" VR1 %s Get next hop ip adress. " % self.vra3g2_with_zero)
        self.cnt = 0
        while self.cnt < 12:
            time.sleep(10)
            self.nexthop = self.VR1_has_VR3_route_nexthop_ip()
            if self.nexthop != self.vrrpip:
                self.cnt = self.cnt + 1
            else:
                self.cnt = 100

        self.step.genInfo(" =================================== ")
        self.step.genInfo("self.vrrpip : %s " % self.vrrpip)
        self.step.genInfo("self.nexthop : %s " % self.nexthop)
        if self.nexthop == self.vrrpip:
            self.step.genInfo((" nexthop self is Disabled, " + lab_credentials.get('ip_1294') + " nexthop is %s correct.") % self.vrrpip)
        else:
            self.step.genInfo((" nexthop self is Disabled, " + lab_credentials.get('ip_1294') + " nexthop should be %s ") % self.vrrpip)
            raise AssertionError((" nexthop self is Disabled, " + lab_credentials.get('ip_1294') + " nexthop should be %s ") % self.vrrpip)

    def RebootSP1(self):
        # self.ospfc=['bgp graceful-restart max-restart-time 120', 'bgp graceful-restart stale-path-time 150', 'no bgp graceful-restart enable', 'no bgp asn 100', 'no bgp neighbor %s ' % self.crouter_vrrp_ip, 'bgp disable']
        # self.sp2.config_SP_OSPF(self.ospfc)
        self.spsessions[0].execute('config t')
        self.spsessions[0].execute('write mem')
        time.sleep(2)
        self.spsessions[0].execute('reboot')
        self.step.genInfo(" Waiting SP1 rebooting .... ")
        time.sleep(120)
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        out2 = self.spsessions[0].execute('show version')
        self.step.genInfo(out2)
        return self.spsessions[0]

    def tearDown(self):
        self.configVRRP(restore=True)
        self.ospfc = ['no interface lan0 shutdown']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no bgp neighbor %s ' % self.vra2_g1, 'no bgp neighbor %s ' % self.vra1_g1,
                      'no bgp neighbor %s' % self.vra2_g2, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no bgp neighbor %s ' % self.vra3_g1, 'no bgp neighbor %s ' % self.vra1_g1, 'no bgp asn 120',
                      'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router bgp 250', ('no ip route ' + lab_credentials.get('ip_0013') + (' 255.255.255.255')),
                ('no ip route ' + lab_credentials.get('ip_0017') + (' 255.255.255.255'))]
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc5 = ['config t', 'no router bgp 120']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)

        vrc6 = ['config t', 'no router bgp 350']
        for x in vrc5:
            self.vrs[2]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
