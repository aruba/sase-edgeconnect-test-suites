import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.test_verify_loopback_each_loopback_map_distinct_index
]
class TestVerifyLoopbackEachLoopbackMapDistinctIndex(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52910: Loopback-12 Verify that each loopback interface map to a distinct ifindex
    author: ytan
    """
    def init(self):
        self.skip_errors = True
        deleteTunnel(self.spsessions)
        self.spsession_shell = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell)

    def test_verify_loopback_each_loopback_map_distinct_index(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep("Create 25 loopback interface")
        for i in range(1, 26):
            self.createLoopbackInterface(self.spsessions[0], interface_name='lo{0}'.format(i), ip_address="{0}.{0}.{0}.{0}".format(i), netmask='255.255.255.0')

        time.sleep(2)
        output = self.spsession_shell.execute('ip addr show | egrep "BROADCAST" | cut -d ":" -f1,2')
        self.step.genInfo(output)
        lines = output.splitlines()

        ids=[]
        for line in lines:
            fields = line.split(":")
            if fields[0].strip() not in ids and fields[1].strip().startswith("lo") and len(fields[1].strip()) > 2:
                ids.append(str(fields[0].strip()))
        assert_true(len(ids) == 25, 'Case failed because there are only {} id instead of 25'.format(len(ids)))

    def tearDown_Case(self):
        try:
            for i in range(1, 26):
                self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo{0}'.format(i))
            list(map(lambda x: x.close(), self.spsessions))
            self.spsession_shell.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




