import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp
]
class test_verify_100_instances_of_vrrp_can_be_configured_on_appliances_and_vrrp_is_functional_on_all_instances(SystemVxoaVRRPTemp_2,TestCase):
    """
    vrrp 28
    Verify that 4 instances of VRRP can be configured on appliances and VRRP is functional on all the instances
    author: wwei
    """


    def test_verify_100_instances_of_vrrp_can_be_configured_on_appliances_and_vrrp_is_functional_on_all_instances(self):

        self.step.genStep("Configure 4 sub interfaces on ecvb")
        data_deployment_ecvb={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1421')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1427')),"wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""},{"ip":(lab_credentials.get('ip_1534')),"mask":"24","vlan":22,"subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""},{"ip":(lab_credentials.get('ip_1589')),"mask":"24","vlan":23,"subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""},{"ip":(lab_credentials.get('ip_1649')),"mask":"24","vlan":24,"subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""},{"ip":(lab_credentials.get('ip_1688')),"mask":"24","vlan":25,"subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1416')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1415')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
        appliancePostBySp("deployment",data_deployment_ecvb,sp=self.sps[1])

        self.step.genStep("Configure 4 sub interfaces on ecvc")
        data_deployment_ecvc={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1422')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1427')),"wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""},{"ip":(lab_credentials.get('ip_1535')),"mask":"24","vlan":22,"subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""},{"ip":(lab_credentials.get('ip_1590')),"mask":"24","vlan":23,"subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""},{"ip":(lab_credentials.get('ip_1650')),"mask":"24","vlan":24,"subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""},{"ip":(lab_credentials.get('ip_1689')),"mask":"24","vlan":25,"subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr3","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1436')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1434')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1431')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1439')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1438')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
        appliancePostBySp("deployment",data_deployment_ecvc,sp=self.sps[2])


        self.step.genStep("Configure 4 vrrps on ecvb")
        data_ecvb=[{"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"25","auth":"","desc":"","enable":"Up","priority":128,"vipaddr":(lab_credentials.get('ip_1426')),"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""},
                   {"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"24","auth":"","desc":"","enable":"Up","priority":128,"vipaddr":(lab_credentials.get('ip_1425')),"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""},
                   {"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"23","auth":"","desc":"","enable":"Up","priority":128,"vipaddr":(lab_credentials.get('ip_1424')),"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""},
                   {"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"22","auth":"","desc":"","enable":"Up","priority":128,"vipaddr":(lab_credentials.get('ip_1423')),"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""}]
        appliancePostBySp("vrrp",data_ecvb,sp=self.sps[1])
        time.sleep(5)

        self.step.genStep("Configure 4 vrrps on ecvc")
        data_ecvc=[{"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"25","auth":"","desc":"","enable":"Up","priority":128,"vipaddr":(lab_credentials.get('ip_1426')),"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""},
                   {"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"24","auth":"","desc":"","enable":"Up","priority":128,"vipaddr":(lab_credentials.get('ip_1425')),"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""},
                   {"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"23","auth":"","desc":"","enable":"Up","priority":128,"vipaddr":(lab_credentials.get('ip_1424')),"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""},
                   {"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"22","auth":"","desc":"","enable":"Up","priority":128,"vipaddr":(lab_credentials.get('ip_1423')),"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""}]
        appliancePostBySp("vrrp",data_ecvc,sp=self.sps[2])
        time.sleep(30)


        self.step.genStep("Verify that the VRRP of all 4 groups perform Election process and the appropriate appliances are selected as VRRP Master depending on first configuration.")
        content_ecvb=applianceGetBySp("vrrp",sp=self.sps[1])[0]
        content_ecvc=applianceGetBySp("vrrp",sp=self.sps[2])[0]
        mode_ecvb=content_ecvb['mode']
        mode_ecvc=content_ecvc['mode']
        assert_equal(mode_ecvb,'master')
        assert_equal(mode_ecvc,'backup')

        content_ecvb_1=applianceGetBySp("vrrp",sp=self.sps[1])[1]
        content_ecvc_1=applianceGetBySp("vrrp",sp=self.sps[2])[1]
        mode_ecvb_1=content_ecvb_1['mode']
        mode_ecvc_1=content_ecvc_1['mode']
        assert_equal(mode_ecvb_1,'master')
        assert_equal(mode_ecvc_1,'backup')

        content_ecvb_2=applianceGetBySp("vrrp",sp=self.sps[1])[2]
        content_ecvc_2=applianceGetBySp("vrrp",sp=self.sps[2])[2]
        mode_ecvb_2=content_ecvb_2['mode']
        mode_ecvc_2=content_ecvc_2['mode']
        assert_equal(mode_ecvb_2,'master')
        assert_equal(mode_ecvc_2,'backup')

        content_ecvb_3=applianceGetBySp("vrrp",sp=self.sps[1])[3]
        content_ecvc_3=applianceGetBySp("vrrp",sp=self.sps[2])[3]
        mode_ecvb_3=content_ecvb_3['mode']
        mode_ecvc_3=content_ecvc_3['mode']
        assert_equal(mode_ecvb_3,'master')
        assert_equal(mode_ecvc_3,'backup')

        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_1423') + " &"))
        time.sleep(5)
        self.step.genStep("Verify that ECVb responds to ICMP request since being VRRP Master")
        tcpdump_ecvb_2=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip_22 in tcpdump_ecvb_2)
        self.connectAppliance()
        time.sleep(1)

        self.tgb['tgsess'].execute("killall -9 ping")
        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_1424') + " &"))
        time.sleep(5)
        self.step.genStep("Verify that ECVb responds to ICMP request since being VRRP Master")
        tcpdump_ecvb_2=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip_23 in tcpdump_ecvb_2)
        self.connectAppliance()
        time.sleep(1)

        self.tgb['tgsess'].execute("killall -9 ping")
        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_1425') + " &"))
        time.sleep(5)
        self.step.genStep("Verify that ECVb responds to ICMP request since being VRRP Master")
        tcpdump_ecvb_2=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip_24 in tcpdump_ecvb_2)
        self.connectAppliance()
        time.sleep(1)

        self.tgb['tgsess'].execute("killall -9 ping")
        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_1426') + " &"))
        time.sleep(5)
        self.step.genStep("Verify that ECVb responds to ICMP request since being VRRP Master")
        tcpdump_ecvb_2=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip_25 in tcpdump_ecvb_2)
        self.connectAppliance()
        time.sleep(1)

        self.step.genStep("change priority vrrps on ecvc")
        data_ecvc=[{"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"25","auth":"","desc":"","enable":"Up","priority":130,"vipaddr":(lab_credentials.get('ip_1426')),"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""},
                   {"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"24","auth":"","desc":"","enable":"Up","priority":130,"vipaddr":(lab_credentials.get('ip_1425')),"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""},
                   {"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"23","auth":"","desc":"","enable":"Up","priority":130,"vipaddr":(lab_credentials.get('ip_1424')),"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""},
                   {"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"22","auth":"","desc":"","enable":"Up","priority":130,"vipaddr":(lab_credentials.get('ip_1423')),"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""}]
        appliancePostBySp("vrrp",data_ecvc,sp=self.sps[2])
        time.sleep(30)

        self.step.genStep("Verify that the VRRP of all 4 groups perform Election process and the appropriate appliances are selected as VRRP Master depending on higher priority.")
        content_ecvb=applianceGetBySp("vrrp",sp=self.sps[1])[0]
        content_ecvc=applianceGetBySp("vrrp",sp=self.sps[2])[0]
        mode_ecvb=content_ecvb['mode']
        mode_ecvc=content_ecvc['mode']
        assert_equal(mode_ecvb,'backup')
        assert_equal(mode_ecvc,'master')

        content_ecvb_1=applianceGetBySp("vrrp",sp=self.sps[1])[1]
        content_ecvc_1=applianceGetBySp("vrrp",sp=self.sps[2])[1]
        mode_ecvb_1=content_ecvb_1['mode']
        mode_ecvc_1=content_ecvc_1['mode']
        assert_equal(mode_ecvb_1,'backup')
        assert_equal(mode_ecvc_1,'master')

        content_ecvb_2=applianceGetBySp("vrrp",sp=self.sps[1])[2]
        content_ecvc_2=applianceGetBySp("vrrp",sp=self.sps[2])[2]
        mode_ecvb_2=content_ecvb_2['mode']
        mode_ecvc_2=content_ecvc_2['mode']
        assert_equal(mode_ecvb_2,'backup')
        assert_equal(mode_ecvc_2,'master')

        content_ecvb_3=applianceGetBySp("vrrp",sp=self.sps[1])[3]
        content_ecvc_3=applianceGetBySp("vrrp",sp=self.sps[2])[3]
        mode_ecvb_3=content_ecvb_3['mode']
        mode_ecvc_3=content_ecvc_3['mode']
        assert_equal(mode_ecvb_3,'backup')
        assert_equal(mode_ecvc_3,'master')

        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_1423') + " &"))
        time.sleep(5)
        self.step.genStep("Verify that ECVc responds to ICMP request since being VRRP Master")
        tcpdump_ecvc_0=self.spsessions[2].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip_22 in tcpdump_ecvc_0)
        self.connectAppliance()
        time.sleep(1)

        self.tgb['tgsess'].execute("killall -9 ping")
        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_1424') + " &"))
        time.sleep(5)
        self.step.genStep("Verify that ECVc responds to ICMP request since being VRRP Master")
        tcpdump_ecvc_1=self.spsessions[2].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip_23 in tcpdump_ecvc_1)
        self.connectAppliance()
        time.sleep(1)

        self.tgb['tgsess'].execute("killall -9 ping")
        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_1425') + " &"))
        time.sleep(5)
        self.step.genStep("Verify that ECVc responds to ICMP request since being VRRP Master")
        tcpdump_ecvc_2=self.spsessions[2].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip_24 in tcpdump_ecvc_2)
        self.connectAppliance()
        time.sleep(1)

        self.tgb['tgsess'].execute("killall -9 ping")
        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_1426') + " &"))
        time.sleep(5)
        self.step.genStep("Verify that ECVc responds to ICMP request since being VRRP Master")
        tcpdump_ecvc_3=self.spsessions[2].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip_25 in tcpdump_ecvc_3)
        self.connectAppliance()
        time.sleep(1)




    def tearDown(self):
        try:
            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp("vrrp",data=[], sp=self.sps[1])
            appliancePostBySp("vrrp",data=[], sp=self.sps[2])

            data_deployment_ecvb={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1421')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1427')),"wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1416')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1415')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
            appliancePostBySp("deployment", data_deployment_ecvb, sp=self.sps[1])

            data_deployment_ecvc={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1422')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1427')),"wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr3","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1436')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1434')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1431')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1439')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1438')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
            appliancePostBySp("deployment", data_deployment_ecvc, sp=self.sps[2])

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


