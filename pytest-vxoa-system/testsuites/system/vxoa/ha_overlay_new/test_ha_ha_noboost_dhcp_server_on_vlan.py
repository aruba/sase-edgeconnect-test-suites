import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common_new,
    pytest.mark.ha_overlay_tunnel_common_vrf,
    pytest.mark.test_ha_ha_noboost_dhcp_server_on_vlan_new
]
class TestHAHANoBoostDhcpServerOnVlan(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-51865: Verification of DHCP Server feature in HA mode.
    author: lyang
    """

    def init(self):
        self.bonding_policy = 1
        self.vlans = [20]
        self.vlan_ip_prefix = '.'.join(re.split(r'\.', self.tb_params['SP1_APPIP'])[0:2])
        self.rangeStart = [30, 120]
        self.rangeEnd = [50, 140]
        self.lease = 60
        self.interfaceName = "eth1"
        self.lanInterfaceName = 'lan0'
        self.vrrp_ip_prefix = self.vlan_ip_prefix
        self.vrrp_ip = "%s.%d.10" % (self.vrrp_ip_prefix, self.vlans[0])
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        self.b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
        self.orig_deploymentjson_spa = copy.deepcopy(self.a_deployment)
        self.orig_deploymentjson_spb = copy.deepcopy(self.b_deployment)
        self.debug = True

    def test_HAHANoBoostDhcpServerOnVlan(self):
        self.unConfigVlanOnTG(interface_name="eth1", vlan_ids=self.vlans)
        self.step.genStep("Configure VLAN sub-interfaces on appliances")
        self.configureSubInterfaceFromAppliance(json_data=self.orig_deploymentjson_spa, interface_name="lan0",
                                                ip_end="11", rangeStart=self.rangeStart[0], rangeEnd=self.rangeEnd[0],
                                                nepk=self.a_ne)
        self.configureSubInterfaceFromAppliance(json_data=self.orig_deploymentjson_spb, interface_name="lan0",
                                                ip_end="12", rangeStart=self.rangeStart[1], rangeEnd=self.rangeEnd[1],
                                                nepk=self.b_ne)
        self.step.genStep("Configure VRRP on SPA and SPB")
        self.spsessions[0].execute("interface %s.%d vrrp 20 ip %s.%d.10" % (
            self.lanInterfaceName, self.vlans[0], self.vrrp_ip_prefix, self.vlans[0]))
        self.spsessions[1].execute("interface %s.%d vrrp 20 ip %s.%d.10" % (
            self.lanInterfaceName, self.vlans[0], self.vrrp_ip_prefix, self.vlans[0]))

        self.configureHA()
        #self.configureInternalSubnet()
        time.sleep(10)

        self.addSubnet()
        self.createOverlay()
        time.sleep(10)
        self.waitForallPTTunnelsup(self.spsessions[0])
        self.before()
        self.send_Traffic_Ping(self.tgs[0], self.tgs[1])

        self.step.genStep("Configure VLAN sub-interfaces on TGA")
        self.configVlanDhcpClientOnTG(interface_name=self.interfaceName, vlans=self.vlans)

        self.verifyFlow()

        self.configureTG()
        self.waitForallPTTunnelsup(self.spsessions[0])
        self.send_PT_Traffic()
        self.verifyPTFlow()
        self.after()

    def configVlanDhcpClientOnTG(self, interface_name, vlans=[]):
        vlan_sub_interfaces_list = []
        self.step.genStep("Config Vlan on TG")
        for vlan in vlans:
            self.step.genInfo("ip link add link %s name %s.%d type vlan id %d"
                              % (interface_name, interface_name, vlan, vlan))
            self.tgs[0]["tgsess"].execute("ip link add link %s name %s.%d type vlan id %d"
                                          % (interface_name, interface_name, vlan, vlan))
            vlan_sub_interfaces_list.append("%s.%d" % (interface_name, vlan))
        time.sleep(3)
        self.vlan_sub_interfaces = " ".join(vlan_sub_interfaces_list)
        self.step.genInfo("Vlan sub interfaces: %s" % self.vlan_sub_interfaces)
        self.tgs[0]["tgsess"].execute("killall dhclient")
        time.sleep(2)

        self.step.genStep("DHCP client to get ip addresses")
        self.step.genInfo("dhclient %s -v" % self.vlan_sub_interfaces)
        self.tgs[0]["tgsess"].execute("dhclient %s -v" % self.vlan_sub_interfaces)
        time.sleep(5)
        res = self.tgs[0]["tgsess"].execute("ps aux |grep dhclient | grep -v grep")
        assert_true('dhclient %s -v' % self.vlan_sub_interfaces in res)
        self.step.genInfo("Acquiring IP Address, waiting for 30s")
        time.sleep(30)
        self.step.genStep("Verify DHCP clients acquired IP Address")
        for vlan in vlans:
            self.verifyDhcpClientGetIpAddress(tg=self.tgs[0], interface_name=interface_name, vlan=vlan)

        self.step.genStep("DHCP client to release ip addresses")
        self.step.genInfo("dhclient %s -r -v" % self.vlan_sub_interfaces)
        self.tgs[0]["tgsess"].execute("dhclient %s -r -v" % self.vlan_sub_interfaces)
        time.sleep(5)
        res = self.tgs[0]["tgsess"].execute("ps aux |grep dhclient | grep -v grep")
        assert_true('dhclient %s -v' % self.vlan_sub_interfaces not in res)

        self.step.genStep("DHCP client to get ip addresses")
        self.step.genInfo("dhclient %s -v" % self.vlan_sub_interfaces)
        self.tgs[0]["tgsess"].execute("dhclient %s -v" % self.vlan_sub_interfaces)
        time.sleep(5)
        res = self.tgs[0]["tgsess"].execute("ps aux |grep dhclient | grep -v grep")
        assert_true('dhclient %s -v' % self.vlan_sub_interfaces in res)
        self.step.genInfo("Acquiring IP Address, waiting for 30s")
        time.sleep(30)
        self.step.genStep("Verify DHCP clients acquired IP Address")
        for vlan in vlans:
            self.verifyDhcpClientGetIpAddress(tg=self.tgs[0], interface_name=interface_name, vlan=vlan)

    def verifyDhcpClientGetIpAddress(self, tg, interface_name, vlan, loop=20):
        for i in range(loop):
            self.step.genInfo(
                "ip addr show %s.%d |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'" % (interface_name, vlan))
            tg_vlan_ip = tg["tgsess"].execute(
                "ip addr show %s.%d |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'" % (interface_name, vlan))
            if tg_vlan_ip == '':
                time.sleep(3)
                continue
            else:
                break
        self.step.genInfo("tg_vlan_ip: %s" % tg_vlan_ip)
        assert_true(str(self.vrrp_ip_prefix) in str(tg_vlan_ip))

    def unConfigVlanOnTG(self, interface_name, vlan_ids=[]):
        self.tgs[0]["tgsess"].execute("killall dhclient")
        time.sleep(5)
        for vlan_id in vlan_ids:
            self.step.genInfo("Remove vlan: %s.%d on tg" % (interface_name, vlan_id))
            self.tgs[0]["tgsess"].execute("ip link del %s.%d" % (interface_name, vlan_id))

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", ip_end='11', rangeStart=100,
                                           rangeEnd=120, nepk=None):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for vlan in self.vlans:
                    vlan_ip = "%s.%d.%s" % (self.vrrp_ip_prefix, vlan, ip_end)
                    mask = "24"
                    prefix = "%s.%d.0/%s" % (self.vrrp_ip_prefix, vlan, mask)
                    ipStart = "%s.%d.%s" % (self.vrrp_ip_prefix, vlan, rangeStart)
                    ipEnd = "%s.%d.%s" % (self.vrrp_ip_prefix, vlan, rangeEnd)
                    gw = "%s" % self.vrrp_ip

                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "%s" % mask,
                        "vlan": "%s" % vlan,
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
                                "prefix": "%s" % prefix,
                                "ipStart": "%s" % ipStart,
                                "ipEnd": "%s" % ipEnd,
                                "gw": [
                                    "%s" % gw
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

        ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, json_data)
        if self.debug:
            self.step.genInfo(ret)

    def tearDown_Case(self):
        self.unConfigVlanOnTG(interface_name="eth1", vlan_ids=self.vlans)
        self.step.genInfo("Restore deployment for appliance.")
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne, self.a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, self.b_deployment)
        self.step.genInfo("Delete VRRP config for %s.%d" % (self.lanInterfaceName, self.vlans[0]))
        self.spsessions[0].execute("no interface %s.%d vrrp 20" % (
            self.lanInterfaceName, self.vlans[0]))
        self.spsessions[1].execute("no interface %s.%d vrrp 20" % (
            self.lanInterfaceName, self.vlans[0]))

    def tearDown(self):
        try:
            self.tearDown_Case()
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])
            self.step.genStep('Restore all settings.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
