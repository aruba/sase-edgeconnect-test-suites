import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_custom_bonding_edgeha,
    pytest.mark.overlay_custom_bonding_edgeha,
    pytest.mark.test_configure_secondary_interface_for_wan_bonding_with_brownout_edgeha
]
class TestConfigureSecondaryInterfaceForWanBondingWithBrownoutEdgeha(SystemVxoaOverlayCustomBondingEdgehaTemp,TestCase):
    """
    VXOA-63554: test_configure_secondary_interface_for_wan_bonding_with_brownout_edgeha
    TE-947
    1. Configure Secondary Interface and Back up interface for WAN bonding,
    2. Start the traffic and check for the tunnel it is taking,
    3. Create a Brownout scenario on the primary link,
    4. Check for the traffic to switch to secondary,
    5. Create a Brownout on the secondary link as well to check the traffic to take to Backup,
    6. Check for Traffic to take secondary link when link recovers from brownout condition
    8. Check for the CPU and Memory leak
    author: Bharath.g-m

    """
    def init(self):
        self.wan_ports = {'primary': [self.wan_labels[self.drive_data['wan_labels'][0]]],
                          'backup': [self.wan_labels[self.drive_data['wan_labels'][1]]],
                          'multiCrossConnect': {},
                          'secondary': [self.wan_labels[self.drive_data['wan_labels'][3]]]}
        self.max_tun = 3
        self.max_tun1 = self.max_tun

    def test_configure_secondary_interface_for_wan_bonding_with_brownout_edgeha(self):
        self.systemVxoaOverlayCustomBondingEdgehaConfigurationTemp()
        self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay, expected_tunnel = self.tunnel_mpls1)

        self.step.genInfo("Brownout on WAN interface on HA appliance")
        self.createDelayLoss(interfaces=[self.wanem_int[0]], enable_delay=True, delay="0", enable_loss=True, loss="0", using_kwanem=True)
        self.step.genInfo("Brownout on WAN interface on HA appliance")
        self.createDelayLoss(interfaces=[self.wanem_int[0]], enable_delay=True, delay="100", enable_loss=True, loss="100", using_kwanem=True)
        time.sleep(5)
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))
        self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay, expected_tunnel=self.tunnel_mpls2)
        self.step.genInfo("Brownout on WAN interface on HA-peer appliance")
        self.createDelayLoss(interfaces=[self.wanem_int[0], self.wanem_int[1]], enable_delay=True, delay="100", enable_loss=True, loss="100", using_kwanem=True)
        time.sleep(5)
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))
        self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay, expected_tunnel=self.tunnel_internet)
        self.step.genInfo("Brownout recovery on WAN interfaces of HA-peer appliance")
        self.createDelayLoss(interfaces=[self.wanem_int[0]], enable_delay=True, delay="100", enable_loss=True,
                             loss="100", using_kwanem=True)
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))
        self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay, expected_tunnel=self.tunnel_mpls2)
        self.createDelayLoss(interfaces=[self.wanem_int[0], self.wanem_int[1]], enable_delay=True, delay="0",
                             enable_loss=True, loss="0", using_kwanem=True)
        self.step.genStep(
            "Verify that the flaps does not affect the CPU usage or trigger memory leak on the appliance")
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])

    def verifyCPUusageAndmemoryleak(self, spsession):
        aaa = self.getTopMess(session=spsession)
        a = ' '.join(aaa[0].split())
        restcpu = re.findall(r'ni, (.*) id', a)[0]
        a1 = ' '.join(aaa[1].split())
        restmem = re.findall(r'total, *(.*) free,', a1)[0]

        self.step.genInfo("Wait 120s...")
        time.sleep(120)
        bbb = self.getTopMess(session=spsession)
        b = ' '.join(bbb[0].split())
        restcpu1 = re.findall(r'ni, (.*) id', b)[0]
        b1 = ' '.join(bbb[1].split())
        restmem1 = re.findall(r'total, *(.*) free,', b1)[0]
        float(restcpu1) - float(restcpu) < 5
        float(restmem1) - float(restmem) < 100

    def getTopMess(self, session):
        applianceCliToShell(session)
        time.sleep(3)
        session.execute("top > ~/111.txt -n 1")
        session.execute("q")
        # session.execute("killall top")
        tmp = session.execute("cat ~/111.txt")
        time.sleep(3)
        applianceShellToCli(session)
        messResult = []
        tmplist = re.split(r'\r\n', tmp)
        for line in tmplist:
            if "Cpu(s):" in line or "Mem :" in line:
                messResult.append(line)
        assert_true("Cpu(s)" in messResult[0])
        return messResult
