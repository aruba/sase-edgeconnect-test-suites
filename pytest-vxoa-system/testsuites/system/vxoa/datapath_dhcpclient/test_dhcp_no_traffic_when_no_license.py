import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.TestDhcpClientNoTrafficWhenNoLicense,
    pytest.mark.skip()
]
class TestDhcpClientNoTrafficWhenNoLicense(FlowsHelpers, DhcpHelpers, TestCase):
    """
    vxoa-3204:Verify traffic couldn't get passed when IP is assigned via DHCP and appliance isn't licensed
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # Nodes info for both appliances
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        # CLI Sessions for both appliances
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.fname = 'vxoa-3204.log'
        tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wan0_subnet = re.findall(r'.*\.', tb_para['SP1_APPIP'])[0] + '0'
        
    def __hasTraffic(self):
        # Traffic could get passed
        # PING <redacted-ip> (<redacted-ip>) 56(84) bytes of data.
        # 64 bytes from <redacted-ip>: icmp_seq=1 ttl=62 time=5.75 ms
        # 64 bytes from <redacted-ip>: icmp_seq=2 ttl=62 time=1.90 ms
        # 64 bytes from <redacted-ip>: icmp_seq=3 ttl=62 time=2.25 ms
        # 64 bytes from <redacted-ip>: icmp_seq=4 ttl=62 time=2.08 ms
        # 64 bytes from <redacted-ip>: icmp_seq=5 ttl=62 time=1.95 ms
        #--- <redacted-ip> ping statistics ---
        # 5 packets transmitted, 5 received, 0% packet loss, time 4006ms
        # rtt min/avg/max/mdev = 1.905/2.792/5.758/1.487 ms
        
        # Traffic couldn't get passed
        # No output 
        self.tgs[0]['tgsess'].execute("nohup ping -c 5 %s > %s &" % (self.tgs[1]['datapath_ip'], self.fname))
        time.sleep(8)
        self.tgs[0]['tgsess'].execute("killall -9 ping")
        log = self.tgs[0]['tgsess'].execute("cat %s" % self.fname)
        self.step.genInfo(log)
        self.tgs[0]['tgsess'].execute("rm -f %s" % self.fname)
        result = re.findall(r'.* (.*) packet loss', log)
        if not result or result[0] == '100%':
            return False
        else:
            return True

    def test_DhcpClientNoTrafficWhenNoLicense(self):
        self.step.genStep("Enable DHCP for wan0.")
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')
        time.sleep(60)
        
        self.step.genStep("Verify wan0 is able to receive IP from DHCP server.")
        response = self.spsessions[0].execute("show system")
        dhcp_ip = re.findall(r'IP Address \(wan0\):\s+([.0-9]+).*?dhcp', response)[0]
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(self.wan0_subnet + '/24')))
        
        self.step.genStep("Verify 1 ovelray tunnel and 2 underlay tunnels are created.")
        self.verifyTunnelsUpCount(self.spsessions, 3)
        
        self.step.genStep("Verify traffic could pass via tunnel.")
        assert_true(self.__hasTraffic())
        
        self.step.genStep("Delete license on appliance.")
        self.cmd = [x for x in self.sps[0]['init_script'].split('\\r\\n') if 'license install' in x][0]
        self.spsessions[0].execute("no %s" % self.cmd)
        time.sleep(10)
        
        self.step.genStep("Verify traffic couldn't get passed.")
        assert_false(self.__hasTraffic())
        
    def tearDown(self):
        try:
            clearAllTgInfos(self.tgs)
            # Restore license and interfaces with static IP
            self.spsessions[0].execute(self.cmd)
            self.restoreInterfaces(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
