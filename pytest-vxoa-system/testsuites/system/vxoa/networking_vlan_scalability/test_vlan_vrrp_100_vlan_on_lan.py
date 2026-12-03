import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_vrrp_100_vlan_on_lan,
    pytest.mark.skip()
]
class TestVlanVRRPVlanOnLan(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49496: Verify the VRRP functionality with VLAN enabled LAN interfaces configured on appliances
    author: ytan
    Disable this test case because it is not stable and sometimes stuck on rest api.
    """
    def test_vlan_vrrp_100_vlan_on_lan(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Create 100 VLAN LAN interfaces with unique "label" on ECVA and ECVB.')
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="lan0", num=self.max_vlan, start=20, appliance_name="spb")
        self.configureSubInterfaceFromAppliance(self.c_deployment, interface_name="lan0", num=self.max_vlan, start=20, appliance_name="spc")

        self.configVlanOnTG(num=self.max_vlan, start=20)
        self.tgs[0]["tgsess"].execute("nohup tcpdump -i eth1 host vrrp.mcast.net > /tmp/log.txt &")
        self.configVRRP(appliance="spb")
        time.sleep(20)
        self.verifyVRRPState(appliance="spb", state="master")
        self.verifyMessages(appliance="spb")

        self.tgs[0]["tgsess"].execute("killall tcpdump")
        self.tgs[0]["tgsess"].execute("nohup tcpdump -i eth1 host vrrp.mcast.net > /tmp/log.txt &")
        self.configVRRP(appliance="spc")
        time.sleep(20)
        self.verifyVRRPState(appliance="spc", state="backup")
        self.verifyMessages(appliance="spb")
        time.sleep(20)

        self.tgs[0]["tgsess"].execute("killall tcpdump")
        self.tgs[0]["tgsess"].execute("nohup tcpdump -i eth1 host vrrp.mcast.net > /tmp/log.txt &")
        self.modifyPriority(appliance="spc", priority=130)
        time.sleep(20)
        self.verifyVRRPState(appliance="spc", state="master")
        self.verifyMessages(appliance="spc")

    def verifyMessages(self, appliance="spb"):
        time.sleep(50)
        for i in range(20,20+self.max_vlan):
            for j in range(100):
                output = self.tgs[0]["tgsess"].execute("cat /tmp/log.txt")
                ip = "10.21.%d.11" % i if appliance=="spb" else "10.21.%d.12" % i
                if "%s > vrrp.mcast.net" % ip in output:
                    break
                else:
                    self.step.genInfo("Try again for %s" % ip)
                    time.sleep(10)
            assert_true("%s > vrrp.mcast.net" % ip in output)
            self.step.genInfo("VRRP advertisement is sent by %s" % ip)

    def verifyVRRPState(self, appliance="spb", state="master"):
        index = 1 if appliance == "spb" else 2
        vrrps = applianceGetBySp(RestURL.VRRP, self.sps[index])
        for vrrp in vrrps:
            if vrrp["interface"] == "lan0":
                continue
            assert_true(vrrp["mode"] == state)
            self.step.genInfo("VRRP interface %s on %s is %s" % (vrrp["interface"], appliance, state))

    def configVRRP(self, appliance="spb"):
        index = 1 if appliance== "spb" else 2
        data = applianceGetBySp(RestURL.VRRP, self.sps[index])
        for i in range(20,20+self.max_vlan):
            """
            interface lan0.21 vrrp 21 ip <redacted-ip>
            interface lan0.21 vrrp 21 description ""
            no interface lan0.21 vrrp 21 preempt
            interface lan0.21 vrrp 21 priority 128
            """
            data.append({
                        "pkt_trace": False,
                        "adv_timer": 1,
                        "preempt": False,
                        "holddown": 10,
                        "auth": "",
                        "desc": "",
                        "enable": "Up",
                        "priority": 128,
                        "vipaddr": "10.21.%d.10" % i,
                        "interface": "lan0.%d" % i,
                        "groupId": i
                      })
            # self.spsessions[index].execute("interface lan0.%d vrrp %d ip 10.21.%d.10" % (i, i, i))
            # # self.spsessions[index].execute('interface lan0.%d vrrp %d description ""' % (i, i))
            # self.spsessions[index].execute('no interface lan0.%d vrrp %d preempt' % (i, i))
            # self.spsessions[index].execute('interface lan0.%d vrrp %d priority 128' % (i, i))
            # # self.spsessions[index].execute('wr m')
            # time.sleep(2)
        self.step.genInfo(str(data))
        appliancePostBySp(RestURL.VRRP, data, self.sps[index])

    def modifyPriority(self, appliance="spb", priority=100):
        index = 1 if appliance == "spb" else 2
        for i in range(20, 20+self.max_vlan):
            self.spsessions[index].execute('interface lan0.%d vrrp %d priority %d' % (i, i, priority))
            self.spsessions[index].execute('interface lan0.%d vrrp %d preempt' % (i, i))

    def configVlanOnTG(self, num=100, start=20):
        for vlan in range(start, start + num):
            self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.%d type vlan id %d" % (vlan, vlan))
            self.tgs[0]["tgsess"].execute(("ifconfig eth1.%d 10.21.%d.20 netmask 255.255.255.0") % (vlan, vlan))

    def unConfigVlanOnTG(self, num=100, start=20):
        for vlan in range(start, start + num):
            self.tgs[0]["tgsess"].execute("ip link del eth1.%d" % vlan)

    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.c_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.vrrps_b = applianceGetBySp(RestURL.VRRP, self.sps[1])
        self.vrrps_c = applianceGetBySp(RestURL.VRRP, self.sps[2])
        self.orig_deploymentjson_c = copy.deepcopy(self.c_deployment)
        self.orig_deploymentjson_b = copy.deepcopy(self.b_deployment)

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100, start=131, appliance_name="spc"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(start, start + num):
                    if appliance_name == "spb":
                        vlan_ip = "10.21.%d.11" % i
                    else:
                        vlan_ip = "10.21.%d.12" % i
                    vlan_id = str(i)
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo("Add total vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2] if appliance_name.startswith("spc") else self.sps[1])
        return ret

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_c, self.sps[2])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        appliancePostBySp(RestURL.VRRP, self.vrrps_b, self.sps[1])
        appliancePostBySp(RestURL.VRRP, self.vrrps_c, self.sps[2])
        self.unConfigVlanOnTG(num=self.max_vlan, start=20)


