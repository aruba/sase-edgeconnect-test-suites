import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_56453_cfd_temp import SystemVxoa56453CFDTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_Remove_addroot_CLIcommand_VXOA_55174_TE_818
]
class test_CFD_Remove_addroot_CLIcommand_VXOA_55174_TE_818(SystemVxoaTemp,TestCase):
    """
    VXOA-: Remove "add root" CLI command - VXOA-55174
    Features: CFD TE-818
    author: Natasha
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)

    def init(self):
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.app_sess = ApplianceSession(self.sp1)

        self.beyond910 = compareApplianceVersion(self.app_sess, "9.1.0")

    def test_CFD_Remove_addroot_CLIcommand_VXOA_55174_TE_818(self):
        self.init()

        lines = []
        expectedStr = [' add root', '', '% Unrecognized command "add".', 'Type "?" for help.']

        self.app_sess.execute("en")
        self.app_sess.execute("config t")
        out = self.app_sess.execute("add root")
        lines.append(out.splitlines())
        if self.beyond910:
            assert_true(expectedStr in lines)
        else:
            assert_true(bool(lines))

        self.app_sess.execute("exit")

        self.app_sess.execute("_spsshell")
        out = self.app_sess.execute("cat /etc/shadow")
        if self.beyond910: #master build changes
            assert_true(re.search("root:\*:\d+:0:99999:7:::", out))
            #assert_true("root:*:10000:0:99999:7:::" in out or "root:*:20225:0:99999:7:::" in out or "root:*:20228:0:99999:7:::" in out)
        else:
            assert_true("root::10000:0:99999:7:::" in out)


    def tearDown(self):
        try:
            self.app_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)