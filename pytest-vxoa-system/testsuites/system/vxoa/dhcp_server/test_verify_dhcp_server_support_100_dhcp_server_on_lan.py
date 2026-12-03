import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_support_100_dhcp_server_on_lan
]
class TestVerifyDhcpServerSupport100DhcpServerOnLan(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-51030: Support of 100 DHCP Servers on the LAN interfaces should be successful with all servers being functional
    author: lyang
    """
    def init(self):
        self.interfaceName = ["eth1", "eth2"]
        self.lanInterfaceNO = [0, 1]
        self.lanInterfaceName = ["lan0", "lan1"]
        self.tgInterface = [1, 2]
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.gw = ""
        self.vlanIdStart = [20, 30]
        self.vlanIdNum = 80
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 60
        self.reboot_required = False
        self.skip_errors = True

    def test_verify_dhcp_server_support_100_dhcp_server_on_lan(self):
        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))
        self.before()

        # Only run test on SPA
        i = 0
        self.unConfigVlanOnTG(self.interfaceName[i], self.vlanIdNum, self.vlanIdStart[i])
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page or with CLI commands:" % self.lanInterfaceName[i])
        self.configureSubInterfaceFromAppliance(json_data=json_data, interface_name=self.lanInterfaceName[i],
                                                num=self.vlanIdNum, vlanIdStart=self.vlanIdStart[i])
        self.step.genStep("Configure vlan and verify dhcp client on TG for %s" % self.interfaceName[i])
        self.configVlanAndVerifyDhcpClientOnTG(interface_name=self.interfaceName[i], num=self.vlanIdNum, start=self.vlanIdStart[i])

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=4, vlanIdStart=20):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(vlanIdStart, vlanIdStart + num):
                    vlan_ip = "10.8.%d.10" % i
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
                        "maxBW": {},
                        "dhcpd": {
                            "type": "server",
                            "server": {
                                "prefix": "10.8.%d.0/24" % i,
                                "ipStart": "10.8.%d.%s" % (i, self.rangeStart),
                                "ipEnd": "10.8.%d.%s" % (i, self.rangeEnd),
                                "gw": [
                                    "10.8.%d.12" % i
                                ],
                                "dns": [],
                                "ntpd": [],
                                "netbios": [],
                                "netbiosNodeType": "B",
                                "maxLease": "3600",
                                "defaultLease": "3600",
                                "options": {},
                                "host": {},
                                "mask": "",
                                "startOffset": "",
                                "endOffset": "",
                                "defGwEnable": False
                            },
                            "relay": {
                                "dhcpserver": [],
                                "option82": False,
                                "option82_policy": "append"
                            }
                        }
                    }
                    mIf["applianceIPs"].append(subInterface_data)

        self.step.genInfo(json_data)
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        #enable vrf non defaul segment on subinterfaces
        if self.beyond9010:
            self.seg_id=self.get_segment_id(segment="Red")
            self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)



    def configVlanAndVerifyDhcpClientOnTG(self, interface_name, num, start):
        vlan_sub_interfaces_list = []
        self.step.genStep("Config Vlan on TG")
        for vlan in range(start, start + num):
            self.step.genInfo("Add vlan: %s.%d on tg" % (interface_name, vlan))
            self.tgs[0]["tgsess"].execute("ip link add link %s name %s.%d type vlan id %d"
                                          % (interface_name, interface_name, vlan, vlan))
            vlan_sub_interfaces_list.append("%s.%d" % (interface_name, vlan))
        self.vlan_sub_interfaces = " ".join(vlan_sub_interfaces_list)
        self.step.genInfo("Vlan sub interfaces: %s" % self.vlan_sub_interfaces)

        self.tgs[0]["tgsess"].execute("killall dhclient")

        self.step.genStep("DHCP client to get ip addresses")
        self.tgs[0]["tgsess"].execute("dhclient %s -v" % self.vlan_sub_interfaces)
        self.step.genInfo("Waiting for 15s")
        time.sleep(360)
        res = self.tgs[0]["tgsess"].execute("ps aux |grep dhclient | grep -v grep")
        assert_true('dhclient %s -v' % self.vlan_sub_interfaces in res)
        self.step.genStep("Verify DHCP client acquired ip addresses")
        for vlan in range(start, start + num):
            self.verifyDhcpClientGetIpAddress(tg=self.tgs[0], interface_name=interface_name, vlan=vlan,
                                              range_start=self.rangeStart, range_end=self.rangeEnd)

        self.step.genStep("DHCP client to release ip addresses")
        self.tgs[0]["tgsess"].execute("dhclient %s.%d -r -v"
                                      "" % (interface_name, vlan))
        self.step.genInfo("Waiting for 15s")
        time.sleep(15)
        res = self.tgs[0]["tgsess"].execute("ps aux |grep dhclient | grep -v grep")
        assert_true('dhclient' not in res)

        self.step.genStep("DHCP client to get ip addresses")
        self.tgs[0]["tgsess"].execute("dhclient %s -v" % self.vlan_sub_interfaces)
        self.step.genInfo("Waiting for 15s")
        time.sleep(15)
        res = self.tgs[0]["tgsess"].execute("ps aux |grep dhclient | grep -v grep")
        assert_true('dhclient %s -v' % self.vlan_sub_interfaces in res)

        self.step.genStep("DHCP client to release ip addresses")
        self.tgs[0]["tgsess"].execute("dhclient %s.%d -r -v" % (interface_name, vlan))
        self.step.genInfo("Waiting for 15s")
        time.sleep(15)
        res = self.tgs[0]["tgsess"].execute("ps aux |grep dhclient | grep -v grep")
        assert_true('dhclient' not in res)

        self.step.genStep("DHCP client to get ip addresses")
        self.tgs[0]["tgsess"].execute("dhclient %s -v" % self.vlan_sub_interfaces)
        self.step.genInfo("Waiting for 15s")
        time.sleep(15)
        res = self.tgs[0]["tgsess"].execute("ps aux |grep dhclient | grep -v grep")
        assert_true('dhclient %s -v' % self.vlan_sub_interfaces in res)

    def unConfigVlanOnTG(self, interface_name, num, start):
        for vlan in range(start, start + num):
            self.step.genInfo("Remove vlan: %s.%d on tg" % (interface_name, vlan))
            self.tgs[0]["tgsess"].execute("ip link del %s.%d" % (interface_name, vlan))

    def restoreConfigforTg(self):
        self.tgs[0]["tgsess"].execute("killall dhclient")
        for i in (0, 1):
            self.unConfigVlanOnTG(self.interfaceName[i], self.vlanIdNum, self.vlanIdStart[i])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore configuration for tg.")
            self.restoreConfigforTg()
            self.step.genInfo("Restore deployment for appliance.")
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            map(lambda x: x.close(), self.spsessions)
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)