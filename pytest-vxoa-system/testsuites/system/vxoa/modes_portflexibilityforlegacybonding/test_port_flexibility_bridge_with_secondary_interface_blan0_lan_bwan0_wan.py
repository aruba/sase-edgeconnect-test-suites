import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase6,
    pytest.mark.port_flexibility1_2,
    pytest.mark.TestPortFlexibilityBridgeWithSecondaryInterfaceBlan0LanBwan0Wan,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityBridgeWithSecondaryInterfaceBlan0LanBwan0Wan(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3707:WEBUI/CLI - Bridge with Secondary Interface - BLAN0-LAN-if, BWAN0-WAN-if
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'bridge'
        self.reboot_required = False
        self.vm_config_required = False
        self.bonding_enabled = True
        self.flow_test_required = False

    def getOrigModeConfig(self):
        return ['system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        interfaceNames = ["bvi0"]
        lanIfs = ["blan0"]
        wanIfs = ["bwan0"]
        self.step.genStep("Verify Port list CLI command")
        self.spsessions[0].execute("no system mode")
        self.spsessions[0].execute("system bonding enable")
        ips = [self.tgs[0]['app_ip']]
        nhs = [re.findall(r'.*\.', ips[0])[0] + '1']
        for i in range(len(interfaceNames)):
            self.spsessions[0].execute("interface %s ip address %s /24 nexthop %s portlist %s,%s" % (interfaceNames[i], ips[i], nhs[i], lanIfs[i], wanIfs[i]))
            self.spsessions[0].execute("system mode bridge %s inbound-max-bw 0" % (interfaceNames[i]))
            self.spsessions[0].execute("system mode bridge %s outbound-max-bw 4000" % (interfaceNames[i]))

        self.step.genStep("Configure the secondary IP address.")
        ip = self.tgs[0]['app_ip']
        ip_sec = "%s%s" % (re.findall(r'.*\.', ip)[0], int(re.findall(r'\d+$', ip)[0]) + 1)
        nh = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("interface %s:1 ip address %s /24 nexthop %s" % (interfaceNames[0], ip_sec, nh))

        self.spsessions[0].execute("write memory")
        self.reboot()
        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        response = self.spsessions[0].execute("show interfaces bvi0")
        assert_true(ips[0] in response)
        assert_true(ip_sec in response)

        self.step.genStep("Verify the routing table is not corrupted after a mode or interface is added")
        self.step.genStep("Verify the interfaces are displayed via the CLI.")

        response = self.spsessions[0].execute("show ip route")
        for i in range(len(interfaceNames)):
            assert_true(interfaceNames[i] in response)

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def test_PortFlexibilityBridgeWithSecondaryInterfaceBlan0LanBwan0Wan(self):
        self.systemVxoaPortFlexibilityTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            time.sleep(15)
            self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            self.restoreVmNetwork()
            time.sleep(100)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
