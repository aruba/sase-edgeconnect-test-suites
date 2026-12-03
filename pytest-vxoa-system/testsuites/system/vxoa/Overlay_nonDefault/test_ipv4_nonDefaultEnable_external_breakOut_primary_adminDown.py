import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import *
from api.common.vmwaretools import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_nonDefaultEnable_external_breakout_primary_adminDown
]
class test_ipv4_nonDefaultEnable_external_breakout_primary_adminDown(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS: test ipv4 nonDefaultEnable external breakout primary adminDown.
    author: cchao
    """

    def init(self):
        self.overlay_name = "OTest7"
        self.bonding_policy = 1
        self.sp2Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tgb1).group() + ".0/24"
        self.sp1Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tga1).group() + ".0/24"
        self.step.genInfo("self.sp2Lan0_with_zero:%s" % self.sp2Lan0_with_zero)
        self.wanem2_IP1 = re.search(r'\d+.\d+.\d+', self.sp1_wan1).group() + ".254"  # self.tb_params['wanem2-eth1']

    def test_ipv4_nonDefaultEnable_external_breakout_primary_adminDown(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [1],
                             "backup": [2]},
                "internetPolicy": {"policyList": ["local_breakout"],
                                   "localBreakout": {
                                       "primary": ["1"],
                                       "backup": ["2"]}
                                   }
                }
        self.configOverlay(data)
        self.step.genStep(" ENABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv4": [
                (lab_credentials.get('ip_2899') + "/16"),
                (lab_credentials.get('ip_3021') + "/16"),

            ],
            "ipv6": [
                (lab_credentials.get('ip6_0836') + "/16")
            ],
            "nonDefaultRoutes": "true"
        }
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        self.step.genInfo(res)
    
        out1 = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.step.genInfo(out1)
        nondefault = out1['nonDefaultRoutes']
        self.step.genInfo("the nondefault : %s" % nondefault)
        if nondefault == False:
            self.step.genInfo(" NON DEFAULT ROUTE feature is disabled. ")
        else:
            self.step.genInfo(" NON DEFAULT ROUTE feature is enabled. ")
            assert (" == NON DEFAULT ROUTE feature is enabled. Please check the reason. == ")
        self.step.genInfo("Wait 60s...")
        time.sleep(60)
        appAout1 = applianceGet(RestURL.INTERNALSUBNETS2)
        self.step.genInfo(appAout1['ipv4'])
        self.step.genInfo(subnet_data["ipv4"])
        for info in subnet_data["ipv4"]:
            assert_true(info in appAout1['ipv4'])
        self.step.genInfo(" appliance A is synchronized with gms Check from appliance RESTapi. ")
        
        # Admin down SP1 wan0
        self.step.genStep("Bring down the SP1 wan0")
        self.spsessions[0].execute("interface wan0 shutdown")
        self.step.genInfo("Wait 30s...")
        time.sleep(30)
        self.sendPingTraffic()
        self.getFlowFromSP1(wanroutingExp='Passthrough_Internet')



        
         

        # Get flow from SP1
        # self.flowthings = Flowlib()
        # self.step.genStep(" Get the 1st appliace the latest flow id. ")
        #self.flow_id = self.sp1.getFlowID(self.vrc1_g1)
        #max1, seq1 = self.flowthings.latest_FlowID_rest(self.tga1_eth1, self.vrc1_g1)
        #self.check_flowID(self.flow_id, max1)        
        #detailInfo1 = self.flowthings.latestFlow_details(max1, seq1)
        # max2, seq2 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrc1_g1), self.sps[0], spip1)
        # detailInfo1 = self.flowthings.flow_details_by_SP(max2, seq2, self.sps[0], spip1)
        # self.step.genInfo('General-Route-SDWAN fabric: %s' % detailInfo1["General"]["Route"]["SDWAN fabric"])
        # self.step.genInfo('General-Route-Internet flow: %s' % detailInfo1["General"]["Route"]["Internet flow"])
        #self.step.genInfo('General-Route-Subnet: %s' % detailInfo1["General"]["Route"]["Subnet"])
        # self.step.genInfo('General-Route-Wan routing: %s' % detailInfo1["General"]["Route"]["WAN routing"])
        # sdwan = detailInfo1["General"]["Route"]["SDWAN fabric"]
        # internetflow = detailInfo1["General"]["Route"]["Internet flow"]
        #subnetInfo = detailInfo1["General"]["Route"]["Subnet"]
        # wanrouting = detailInfo1["General"]["Route"]["WAN routing"]
        # flag1 = 0
        # m1 = re.search(r'Passthrough_', wanrouting)
        # m2 = re.search(r'nexthop_%s_wan2' % self.vrb5_g4, wanrouting)
        # if m1 != None and internetflow == 'Yes' and m2 != None :
        #     flag1 = 1
        #     self.step.genInfo(" External flow, internet policy - traffic forward out SP1 wan2 which is secondary because primary admin down. ")
        # else:
        #     self.step.genInfo(" Should be External flow, internet policy - traffic forward out SP1 wan2 which is secondary because primary admin down. ")
        #     assert_equal(flag1, '1')

    def configOverlay(self, data=""):
        self.noIPSLAInOverlay()
        self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'].upper(), self.overlay_name)
        self.tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[1]['name'].upper()
        self.tunnel_overlay2 = "to_%s_%s" % (self.sps[0]['name'].upper(), self.overlay_name)
        self.tunnel_mpls2 = "to_%s_MPLS-MPLS" % self.sps[0]['name'].upper()

        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        if (data==""):
            data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                    'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                    "bondingPolicy": self.bonding_policy,
                    "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                         self.wan_labels[self.drive_data['wan_labels'][1]]],
                                "backup": [],
                                }
                    }
        #self.ol_id = self.gmsrest.addOverlay(data)
        #self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=3))
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['ospfreg-ecva', 'ospfreg-ecvb']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)

        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3)
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=3)