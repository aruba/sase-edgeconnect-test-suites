import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from api.common.gmsrestsession import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.Flowlib import *
from api.common.vmwaretools import *
from conftest import assert_equal
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_ipv6_nonDefaultDisable_match_InternalSubnetTable
]

class Test_ipv4_ipv6_nonDefaultDisable_match_InternalSubnetTable(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS: test ipv4 ipv6 nonDefaultDisable match Internal Subnet Table.
    author: zdai
    """

    def init(self):
        self.overlay_name = "OTest7"
        self.bonding_policy = 1
        self.sp2Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tgb1).group() + ".0/24"
        self.sp1Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tga1).group() + ".0/24"
        self.step.genInfo("self.sp2Lan0_with_zero:%s" % self.sp2Lan0_with_zero)
        self.wanem2_IP1 = re.search(r'\d+.\d+.\d+', self.sp1_wan1).group() + ".254" #self.tb_params['wanem2-eth1']

    def test_ipv4_ipv6_nonDefaultDisable_match_InternalSubnetTable(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [1],
                             "backup": []},
                "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                   "localBreakout": {
                                       "primary": ["1"]}
                                   }
                }
        self.configOverlay(data)
        fhipv4 = open(os.path.dirname(__file__) + "/ipv4data512.txt", "r")
        ar1 = []
        for line in fhipv4:
            self.step.genInfo(line)
            line = line.replace('\n', '')
            line = line + "/32"
            ar1.append(line)
        self.step.genInfo(" ======================================================== ")
        self.step.genInfo(ar1)
        fhipv4.close()

        fhipv6 = open(os.path.dirname(__file__) + "/ipv6data512new.txt", "r")
        ar1ipv6 = []
        for line in fhipv6:
            self.step.genInfo(line)
            line = line.replace('\n', '')
            line = line + "/128"
            ar1ipv6.append(line)
        self.step.genInfo(" ======================================================== ")
        self.step.genInfo(ar1ipv6)
        fhipv6.close()
        subnet_data = {
            "ipv4": ar1,
            "ipv6": ar1ipv6,
            "nonDefaultRoutes": "true"
        }

        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        # self.step.genInfo(res)
        out1 = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.step.genInfo(out1)
        nondefault = out1['nonDefaultRoutes']
        self.step.genInfo("the nondefault : %s" % nondefault)
        if nondefault == False:
            self.step.genInfo(" NON DEFAULT ROUTE feature is disabled. ")
        else:
            self.step.genInfo(" NON DEFAULT ROUTE feature is enabled. ")
        self.step.genInfo("Wait 60s...")
        time.sleep(60)
        appAout1 = applianceGet(RestURL.INTERNALSUBNETS2)
        self.step.genInfo(appAout1['ipv4'])
        self.step.genInfo(subnet_data["ipv4"])
        for info in subnet_data["ipv4"]:
            assert_true(info in appAout1['ipv4'])

        #create static route to self.tga1_eth1 in SP1 and advertise to SP2
        self.step.genStep(" Config static route to self.tga1_eth1 in SP1 and advertise to SP2. ")
        spa_cmd = ["subnet %s nexthop %s interface lan0" % (self.sp1Lan0_with_zero, self.vr1_g1)]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        self.step.genInfo("Wait 10s...")
        time.sleep(10)
        self.sendPingTraffic()
        self.getFlowFromSP1(wanroutingExp='Passthrough')
        # if self.beyond8210:
        #     self.getFlowFromSP1(wanroutingExp='Passthrough')
        # else:
        #     self.getFlowFromSP1(wanroutingExp='pass-through')

        # Get flow from SP1  
        # noInternet = 0
        # self.step.genInfo('Supposed to have the flow detail : %s' % detailInfo1)
        # self.step.genInfo(json.dumps(detailInfo1, indent=4))
        #
        # self.step.genInfo('General-Route-SDWAN fabric: %s' % detailInfo1["General"]["Route"]["SDWAN fabric"])
        #self.step.genInfo1('General-Route-Internet flow: %s' % detailInfo1["General"]["Route"]["Internet flow"])
        # self.step.genInfo('General-Route-Subnet: %s' % detailInfo1["General"]["Route"]["Subnet"])
        # subnetInfo = detailInfo1["General"]["Route"]["Subnet"]
        # wanrouting = detailInfo1["General"]["Route"]["WAN routing"]
        # flag1 = 0
        # m1 = re.search(r'%s' % self.vrc1g1_with_zero, subnetInfo)
        # m2 = re.search(r'_%s' % self.ol, wanrouting)
        # if m1 != None and m2 != None and noInternet == 0:
        #     flag1 = 1
        #     self.step.genInfo(" Traffic go through overlay from SP1 to SP2. ")
        # else:
        #     self.step.genInfo(" Traffic NOT go through overlay. ")
        #     assert_equal(flag1, '1')

        # Get flow from SP2   
        
        # flag2 = 0
        #max2, seq2 = self.flowthings.latest_FlowID_rest(self.tga1_eth1, self.vrc1_g1, app=2)     
        # max20, seq20 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrc1_g1), self.sps[1], spip2)
        # self.step.genInfo('The value : %s ' % self.sp1Lan0_with_zero)
        #detailInfo2 = self.flowthings.latestFlow_details(max2, seq2, app=2)
        # detailInfo2 = self.flowthings.flow_details_by_SP(max20, seq20, self.sps[1], spip2)
        #self.step.genInfo('General-Route-SDWAN fabric: %s' % detailInfo2["General"]["Route"]["SDWAN fabric"])
        #self.step.genInfo('General-Route-Internet flow: %s' % detailInfo2["General"]["Route"]["Internet flow"])
        # self.step.genInfo('General-Route-Subnet: %s' % detailInfo2["General"]["Route"]["Subnet"])
        # self.step.genInfo('General-Route-Wan routing: %s' % detailInfo2["General"]["Route"]["WAN routing"])
        #sdwan = detailInfo2["General"]["Route"]["SDWAN fabric"]
        #internetflow = detailInfo2["General"]["Route"]["Internet flow"]
        # subnetInfo = detailInfo2["General"]["Route"]["Subnet"]
        # wanrouting = detailInfo2["General"]["Route"]["WAN routing"]
        #
        # m1 = re.search(r'%s' % self.tga1Eth1_with_zero, subnetInfo)
        # m2 = re.search(r'_%s' % self.ol, wanrouting)
        # if m1 != None and m2 != None:
        #     flag2 = 1
        #     self.step.genInfo(" Traffic go through overlay from SP2 to SP1. ")
        # else:
        #     self.step.genInfo(" Traffic NOT go through overlay from SP2 to SP1. ")
        #     assert_equal(flag2, '1')
        #
        # self.tgs[0]['tgsess'].execute("killall -9 ping")
        # self.cleanup_ping()