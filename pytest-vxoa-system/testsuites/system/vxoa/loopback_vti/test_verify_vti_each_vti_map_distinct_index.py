import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.loopback,
    pytest.mark.test_verify_vti_each_vti_map_distinct_index
]
class TestVerifyVTIEachVTIMapDistinctIndex(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52919: VTI-8 Verify that each VTI interface map to a distinct ifindex
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.spsession_shell = ApplianceSession(self.sps[1])
        applianceCliToShell(self.spsession_shell)

    def test_verify_vti_each_vti_map_distinct_index(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr3"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[1]['vr_sess'])

        self.step.genStep("Create 25 loopback interface")
        for i in range(1, 26):
            self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec{0}".format(i), s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")

        #Comment the code because some tunnel will not be up because they are using same source ip and dest ip.
        # for i in xrange(1, 26):
        #     self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec{0}".format(i))

        for i in range(1, 26):
            self.createVTIInterfaceCLI(self.spsessions[1], local_ip="172.2.1.{0}".format(i), ipsec_tunnel="bgp_ipsec{0}".format(i), vti_interface="vti{0}".format(i))

        time.sleep(2)
        output = self.spsession_shell.execute('ip addr show | egrep "BROADCAST" | cut -d ":" -f1,2')
        self.step.genInfo(output)
        lines = output.splitlines()

        ids = []
        for line in lines:
            fields = line.split(":")
            if fields[0].strip() not in ids and fields[1].strip().startswith("vti") and len(fields[1].strip()) > 2:
                ids.append(str(fields[0].strip()))
        assert_true(len(ids) == 25, 'Case failed because there are only {} id instead of 25'.format(len(ids)))

    def tearDown_Case(self):
        try:
            for i in range(1, 26):
                self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti{0}".format(i))
                self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec{0}".format(i))
            list(map(lambda x: x.close(), self.spsessions))
            self.spsession_shell.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




