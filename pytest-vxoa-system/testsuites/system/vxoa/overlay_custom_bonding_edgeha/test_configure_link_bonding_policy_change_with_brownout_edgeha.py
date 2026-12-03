import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_custom_bonding_edgeha,
    pytest.mark.overlay_custom_bonding_edgeha,
    pytest.mark.test_configure_link_bonding_policy_change_with_brownout_edgeha
]
class TestConfigureLinkBondingPolicyChangeWithBrownoutEdgeha(SystemVxoaOverlayCustomBondingEdgehaTemp,TestCase):
    """
    VXOA-63552: test_configure_link_bonding_policy_change_with_brownout_edgeha
    TE-947
    1. Configure the overlay with Custom bonding in the EdgeHA setup
    2. Change the Bonding policy to High-Availability,
    3. Check for the Brownout scenario
    author: Bharath.g-m

    """
    def init(self):
        self.wan_ports = {'primary': [self.wan_labels[self.drive_data['wan_labels'][0]]],
                          'backup': [self.wan_labels[self.drive_data['wan_labels'][1]]],
                          'multiCrossConnect': {},
                          'secondary': [self.wan_labels[self.drive_data['wan_labels'][3]]]}
        self.max_tun = 3
        self.max_tun1 = self.max_tun

    def test_configure_link_bonding_policy_change_with_brownout_edgeha(self):
        self.systemVxoaOverlayCustomBondingEdgehaConfigurationTemp()
        self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay, expected_tunnel = self.tunnel_mpls1)
        self.checkBondingPolicy(overlay=self.overlay_name, expected_bonding_policy=self.bonding_policy)
        self.step.genStep("Change the Bonding policy to High-Availability")
        self.updateOverlay(data={'bondingPolicy': 1})
        self.checkBondingPolicy(overlay=self.overlay_name, expected_bonding_policy='ha')
        self.step.genInfo("reset of loss and latency on wanem")
        self.createDelayLoss(interfaces=[self.wanem_int[0], self.wanem_int[1]], enable_delay=True, delay="0", enable_loss=True, loss="0", using_kwanem=True)
        self.step.genInfo("Brownout on WAN interface on HA appliance")
        self.createDelayLoss(interfaces=[self.wanem_int[0]], enable_delay=True, delay="100000", enable_loss=True, loss="90", using_kwanem=True)
        time.sleep(30)
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))
        self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay, expected_tunnel=self.tunnel_mpls2)
        self.step.genInfo("Brownout on WAN interface on HA-peer appliance")
        self.createDelayLoss(interfaces=[self.wanem_int[0], self.wanem_int[1]], enable_delay=True, delay="100000", enable_loss=True, loss="90", using_kwanem=True)
        time.sleep(60)
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))
        self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay, expected_tunnel=self.tunnel_internet)
        self.step.genInfo("Brownout recovery on WAN interfaces of HA-peer appliance")
        self.createDelayLoss(interfaces=[self.wanem_int[0]], enable_delay=True, delay="100000", enable_loss=True,
                             loss="90", using_kwanem=True)
        time.sleep(60)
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
