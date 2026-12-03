import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp,
    pytest.mark.test_vrrp_bug_fixed_30870
]
class test_vrrp_bug_fixed_30870(SystemVxoaVRRPTemp_2,TestCase):
    """
    vrrp,
    VXOA-30870,
    The appliance configured vrrp for lan0 and wan0 and up as below, lan0 has nexthop configured.
    Remove the lan0 nexthop,
    The vrrp entries are not deleted.
    author: wwei
    """


    def test_vrrp_bug_fixed_30870(self):
        self.step.genStep("Configure vrrp on ecvb")
        data_ecvb=[{"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"10","auth":"","desc":"","enable":"Up","priority":128,"vipaddr":(lab_credentials.get('ip_1417')),"interface":"wan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""},{"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"auth":"","desc":"","enable":"Up","priority":128,"vipaddr":(lab_credentials.get('ip_1420')),"interface":"lan0","groupId":"11","mode":"master","master_transitions":1,"masterip":(lab_credentials.get('ip_1421')),"uptime":"0 days 8 hrs 26 mins 24 secs ","vipowner":False,"vmac":"00:0c:29:0f:c6:83","priorityState":128,"id":0}]
        appliancePostBySp(RestURL.VRRP,data_ecvb,sp=self.sps[1])

        self.step.genStep("remove lan0 nexthop on vxb.")
        # deployment_data={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":"<redacted-ip>","mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"4","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":"<redacted-ip>","mask":"24","subif":"","wanNexthop":"<redacted-ip>","wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"1","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
        deployment_data = applianceGetBySp("deployment", sp=self.sps[1])
        deployment_data['modeIfs'][0]['applianceIPs'][0]['wanNexthop'] = ""
        appliancePostBySp("deployment", deployment_data, sp=self.sps[1])

        self.step.genStep("check vrrp on ecvb,the vrrp entries are not deleted.")
        content_ecvb=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])
        b=len(content_ecvb)
        assert_true(b==2)

        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("restore lan0 nexthop on vxb.")
            deployment_data={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1421')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1427')),"wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"4","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1416')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1415')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"1","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
            appliancePostBySp("deployment", deployment_data, sp=self.sps[1])

            self.step.genStep("restore vrrp on vxb.")
            data_ecvb = []
            appliancePostBySp(RestURL.VRRP, data_ecvb, sp=self.sps[1])

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


