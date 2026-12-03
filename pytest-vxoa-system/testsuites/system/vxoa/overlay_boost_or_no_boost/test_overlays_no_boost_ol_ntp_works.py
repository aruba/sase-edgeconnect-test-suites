import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_overlay_boost,
    pytest.mark.overlays_boosts_common,
    pytest.mark.TestOverlaysNoBoostNTPWorks,
    pytest.mark.skip()
]
class TestOverlaysNoBoostNTPWorks(SystemVxoaBoostPerOverlayTemp, FlowsHelpers, TestCase):
    """
    vxoa-4128: Overlays with No Boost- Verify that NTP status is ok
    Need to install sshpass on tga
    author: ytan
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        self.isBoost = False
        self.tgs = createSpecificTgInfos(["tga", "tgb"])  # This name is from Components section
        self.pos = 0

    def before(self):
        # output = self.spsessions[0].execute("show route-map map1 20000")
        # assert_true('%s overlay' % self.ol in output)
        #
        # output = self.spsessions[0].execute("show opt-map map1 stats")
        # assert_false('Priority 20000:' in output)

        output = self.spsessions[0].execute("ntp status")

        if self.drive_data['ntp'][0] not in output:
            ips = re.findall(r'([1-9]+.[0-9]+.[0-9]+.[0-9]+)', output)
            for ip in ips:
                self.spsessions[0].execute("no ntp server %s" % ip)

            self.spsessions[0].execute("ntp server %s" % self.drive_data['ntp'][0])
            self.spsessions[0].execute("ntp enable")

            time.sleep(100)
            output = self.spsessions[0].execute("ntp status")

        assert_true('Peer status: okay' in output)
        assert_true('Packet status: okay' in output)

    def test_OverlaysNoBoostNTPWorks(self):
        self.systemVxoaBoostPerOverlayTemp()
        # self.before()
        # self.after()


    def after(self):
        output = self.tgs[0]['tgsess'].execute("sshpass -p admin ssh admin@%s" % self.tb_para["SP1_APPIP"])

        #spsession.sendline("con t")
        #spsession.PROMPT = r"%s \(config\) \# " % spsession.hostname
        #spsession.prompt()

        self.step.genStep(self.get_Output(output))
        output = self.tgs[0]['tgsess'].execute("en")
        self.step.genStep(self.get_Output(output))
        output = self.tgs[0]['tgsess'].execute("con t")
        self.step.genStep(self.get_Output(output))

        self.step.genStep("Disable mgmt0 interface and verify ntp status ok.")
        output = self.tgs[0]['tgsess'].execute("interface mgmt0 shutdown")
        self.step.genStep(self.get_Output(output))

        time.sleep(20)
        output = self.tgs[0]['tgsess'].execute("ntp disable")
        self.step.genStep(self.get_Output(output))

        output = self.tgs[0]['tgsess'].execute("ntp enable")
        self.step.genStep(self.get_Output(output))
        time.sleep(200)

        output = self.tgs[0]['tgsess'].execute("ntp status")
        self.step.genStep(self.get_Output(output))
        assert_true('Peer status: okay' in output)
        assert_true('Packet status: okay' in output)

        output = self.tgs[0]['tgsess'].execute("no interface mgmt0 shutdown")
        self.step.genStep(self.get_Output(output))

        output = self.tgs[0]['tgsess'].execute("wr m")
        self.step.genStep(self.get_Output(output))

    def get_Output(self, all_Output):
        output_lines = all_Output.splitlines()
        output = output_lines[self.pos:]
        self.pos = len(output_lines) - 1
        return  "\r\n".join(output)

    def tearDown(self):
        output = self.tgs[0]['tgsess'].execute("no interface mgmt0 shutdown")
        self.step.genStep(self.get_Output(output))

        output = self.tgs[0]['tgsess'].execute("wr m")
        self.step.genStep(self.get_Output(output))
