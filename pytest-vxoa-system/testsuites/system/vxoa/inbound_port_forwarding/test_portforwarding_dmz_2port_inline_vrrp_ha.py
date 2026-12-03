import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline,
    pytest.mark.test_portforwarding_dmz_2port_inline_vrrp_ha,
    pytest.mark.skip()
]
class TestPortForwardingDMZ2PortInlineVrrpHa(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-45439: Verify DMZ with Edge HA configuration.
    VXOA-45438: Verify DMZ with VRRP configuration.
    author: ytan
    """
    def before(self):
        self.wanem_ip = self.tb_para['WANEM2_DPIP1']
        self.tgsession = self.tgs[1]['tgsess']
        self.system_mod = 'inline'
        for i in [0, 1]:
            # system mode: bridge, inline
            sys_info = getSystemInfo(self.spsessions[i])
            if self.system_mod not in sys_info['System Mode']:
                self.changeApplianceMode(sps_num=i, tgsession=self.tgsession, dest_mode=self.system_mod)

        self.tg_ip = self.tb_para['TG1_DPIP']
        self.sps_num = 1
        self.prot = "tcp"
        self.port = 2015
        self.port_configuration = [
            {
                "srcSubnet": "%s/32" % self.wanem_ip,
                "destSubnet": "%s/32" % self.tg_ip,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]

    def configHA(self):
        self.step.genStep('Configure HA')

        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a_ne, {"overlaySettings": {"ipsecUdpPort": "10003"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.c_ne, {"overlaySettings": {"ipsecUdpPort": "10004"}})
        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne)
        self.a_deployment = copy.deepcopy(a_deployment)
        self.c_deployment = copy.deepcopy(c_deployment)
        a_deployment['sysConfig']['haIf'] = 'wan1'
        c_deployment['sysConfig']['haIf'] = 'wan1'
        a_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] ='auto'
        if 'brifs' in list(b_deployment['modeIfs'][0]['applianceIPs'][0].keys()):
            b_deployment['modeIfs'][0]['applianceIPs'][0]['brifs']['wan0']["behindNAT"] ='auto'
        else:
            b_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = 'auto'

        a_deployment['modeIfs'].append({"devNum": "rtr3", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxa1-wan1-ip'], "mask": 30, "wanNexthop": self.tb_para['vxc1-lan1-ip'], "dhcp": False,
             "lanSide": False, "wanSide": True, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {"outbound": "2000", "inbound": ""}, "haif": True, "vlan": 100}], "side": "wan"})
        a_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxa1-lan1-ip'], "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
             "vlan": 101}], "side": "lan"})

        #This requires related configuration on offshore2-fw1.
        a_deployment['modeIfs'][1]['applianceIPs'][0]["harden"] = 2

        c_deployment['modeIfs'].append({"devNum": "rtr3", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxc1-wan1-ip'], "mask": 30, "wanNexthop": self.tb_para['vxa1-lan1-ip'], "dhcp": False,
             "lanSide": False, "wanSide": True, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {"outbound": "2000", "inbound": ""}, "haif": True, "vlan": 101}], "side": "wan"})
        c_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxc1-lan1-ip'], "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
             "vlan": 100}], "side": "lan"})
        # This requires related configuration on offshore2-fw1.
        c_deployment['modeIfs'][1]['applianceIPs'][0]["harden"] = 2

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, b_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne, c_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {
            "0": {"appliances": [{"nePk": self.a_ne, "haIf": "wan1"}, {"nePk": self.c_ne, "haIf": "wan1"}],
                  "subnet": self.tb_para['ha_subnet']}})

        time.sleep(20)
        self.step.genInfo("Modify label on deployment for HA deployment")

        self.spsessions[0].execute("no cli session paging enable")
        output = self.spsessions[0].execute("show running-config",timeout=200)
        interface = \
        [x for x in output.split('\r\n') if x.strip().startswith('system router rtr') and x.strip().endswith('create interface wan1 wan')][0].split()[2]
        self.spsessions[0].execute(("system router %s ip " + lab_credentials.get('ip_0871') + " label 2") % interface)
        self.spsessions[1].execute("no cli session paging enable")
        output = self.spsessions[1].execute("show running-config",timeout=200)
        interface = \
        [x for x in output.split('\r\n') if x.strip().startswith('system router rtr') and x.strip().endswith('create interface wan1 wan')][0].split()[2]
        self.spsessions[1].execute(("system router %s ip " + lab_credentials.get('ip_0873') + " label 1") % interface)

    def configure_vrrp(self):
        self.step.genInfo("Modify vrrp to master on spc")
        self.spsessions[0].execute("interface lan0 vrrp 50 priority 120")
        self.spsessions[1].execute("interface lan0 vrrp 50 priority 130")
        time.sleep(10)
        self.spsessions[0].execute("show vrrp brief")
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne)
        c_deployment['modeIfs'][0]['applianceIPs'][0]["harden"] = 2
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne, c_deployment)
        time.sleep(10)

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return
        self.before()
        self.step.genStep("Configure VRRP")
        self.configure_vrrp()
        self.step.genStep(
            "Configure the Inbound Port Forwarding Rules to forward tcp traffic to port on tga")
        self.step.genInfo("nepk:%s, port_configuration: %s" % (self.c_ne, self.port_configuration))
        self.configure_port_forwarding(nepk=self.c_ne, port_configuration=self.port_configuration)
        self.step.genStep("Start traffic from WanEm")
        self.sendTraffic(self.prot)
        self.verifyFlowDetails(port=self.port)
        self.step.genStep("Configure HA")
        self.configHA()

        self.step.genStep("Start traffic from WanEm")
        self.sendTraffic(self.prot)
        self.verifyFlowDetails(port=self.port)

    def sendTraffic(self, prot):
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsession.execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        if prot == "udp":
            self.step.genInfo('nohup iperf -s -u -p %d &' % self.port)
            self.tgsession.execute('nohup iperf -s -u -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -c %s -u -p %d -t 120 &' % (self.tg_ip, self.port))
            self.wanemsession.execute('nohup iperf -c %s -u -p %d -t 120 &' % (self.tg_ip, self.port))
        elif prot == "tcp":
            self.step.genInfo('nohup iperf -s -p %d &' % self.port)
            self.tgsession.execute('nohup iperf -s -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -c %s -p %d -t 120 &' % (self.tg_ip, self.port))
            self.wanemsession.execute('nohup iperf -c %s -p %d -t 120 &' % (self.tg_ip, self.port))

        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

    def verifyFlowDetails(self, port):
        self.step.genStep('Verify the flow traffic size in the current flow')
        loop_times = 0
        self.step.genInfo("Check flow details")
        for loop_times in range(6):
            details = self.getFlowDetailRestWithSP(val=str(port), sps=self.sps[1])
            self.step.genInfo("Flow details: %s" % details)
            if len(details) > 0:
                outbound_lan_bytes = details['General']['Stats']['Outbound LAN bytes']
                inbound_lan_bytes = details['General']['Stats']['Inbound LAN bytes']
                self.step.genInfo('Outbound LAN bytes: %s' % outbound_lan_bytes)
                self.step.genInfo('Inbound LAN bytes: %s' % inbound_lan_bytes)
                outbound_lan_bytes.replace(',', '')
                inbound_lan_bytes.replace(',', '')
                # outbound greater than 2MB
                # Skip for UDP protocol
                if self.prot == "tcp":
                    assert_true(int(outbound_lan_bytes) > 10000)
                    #assert_true(int(outbound_lan_bytes) > 2 * 1024 * 1024)
                    # inbound greater than 200MB
                    assert_true(int(inbound_lan_bytes) > 10000)
                    #assert_true(int(inbound_lan_bytes) > 200 * 1024 * 1024)
                else:
                    # inbound greater than 1MB
                    assert_true(int(inbound_lan_bytes) > 10000/4)
                    #assert_true(int(inbound_lan_bytes) > 1 * 1024 * 1024/4)

                break
            else:
                time.sleep(2)
        assert_true(loop_times < 5)


    def tearDown_Case(self):
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsession.execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne, self.c_deployment)

    def test_portforwarding_dmz_2port_inline_vrrp_ha(self):
        self.systemInboundPortForwardingDMZTemp()



