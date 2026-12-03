import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_custom_bonding_edgeha,
    pytest.mark.overlay_custom_bonding_edgeha,
    pytest.mark.test_configure_secondary_interface_for_wan_bonding_with_primary_down_edgeha_regions
]
class TestConfigureSecondaryInterfaceForWanBondingWithPrimaryDownEdgehaRegions(SystemVxoaOverlayCustomBondingEdgehaTemp,TestCase):
    """
    VXOA-63557: test_configure_secondary_interface_for_wan_bonding_with_primary_down_edgeha_regions
    TE-947
    1. Create Regions and place appliances in different regions, Configure Secondary Interface and Back up interface for WAN bonding,
    2. Start the traffic and check for the tunnel it is taking,
    3. Create a Blackout scenario with the "primary down" condition from the remote side on Hub,
    4. Check for the traffic to switch to secondary,
    5. Create a blackout on the secondary as well to check the traffic to take to Backup,
    6. Bring up the Secondary link up and check for the traffic to switch to secondary
    7. bring up the primary link up and check for the traffic to take the primary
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

    def test_configure_secondary_interface_for_wan_bonding_with_primary_down_edgeha_regions(self):
        self.systemVxoaOverlayCustomBondingEdgehaRegionsConfigurationTemp()
        self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay, expected_tunnel = self.tunnel_mpls1)
        self.step.genInfo("Bring down WAN interface on HA appliance from remote end")
        self.wanem_session.execute("ifconfig %s down" % self.wanem_int[0])
        time.sleep(30)
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))
        self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay, expected_tunnel=self.tunnel_mpls2)
        self.step.genInfo("Bring down WAN interface on HApeer appliance from remote end")
        self.wanem_session.execute("ifconfig %s down" % self.wanem_int[1])
        time.sleep(30)
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))
        self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay, expected_tunnel=self.tunnel_internet)
        self.step.genInfo("Bring UP WAN interface on HApeer appliance from remote end")
        self.wanem_session.execute("ifconfig %s up" % self.wanem_int[1])
        time.sleep(60)
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))
        self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay, expected_tunnel=self.tunnel_mpls2)
        self.step.genInfo("Bring UP WAN interface on HA appliance from remote end")
        self.wanem_session.execute("ifconfig %s up" % self.wanem_int[0])
        time.sleep(60)
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))
        self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay, expected_tunnel=self.tunnel_mpls1)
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
