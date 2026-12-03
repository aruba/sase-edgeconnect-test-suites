import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.esw5,
    pytest.mark.test_vxoa_esw5_shaping_tc03
]


class test_vxoa_esw5_shaping_tc03(esw5_shaping_per_interface_temp, TestCase):
    """
    VXOA-:  Verify Per Interface can be enabled in Inbound Total Wan shaper config..

    author: Vasundhara
    Catagory/Group:
    Feature: ESW 5
    Supported Version: <redacted-ip>+
    Keywords: Inbound Shaper

    Test Steps:
| Step   | Description                                                                                           |
|--------|-------------------------------------------------------------------------------------------------------|
|Go to Shaper -> Inbound -> Shaper -> Select Total Wan from dropdown
Enable Per interface and verify its enabled.
Binding to check /cn/tunneld/system/config/shaperinbound/wan/if_shaping_enable
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.init()
        self.wan_names = 'wan'
        self.accuracy = random.sample(list(range(0,1000000)),3)
        self.interface = "wan"
        self.bw = 50000

    def test_vxoa_shaping_limits_tc03(self):
        self.step.genInfo("Verify Per Interface can be enabled in Inbound Total Wan shaper config.")
        #config
        self.step.genStep('Config %s with' % (self.wan_names))
        self.spsessions[0].execute('shaper inbound %s interface enable' % self.wan_names)
        # Get current wan config
        self.step.genStep("Get inbound shapers %s config by REST" % self.wan_names)
        wan_config = applianceGet(RestURL.SHAPERS_INBOUND + '/%s' % self.wan_names)
        assert_true(wan_config["if_shaping_enable"] == True)
        self.step.genStep("Binding to check /cn/tunneld/system/config/shaperinbound/wan/if_shaping_enable")
        output = self.spsessions[0].execute("internal q i s /cn/tunneld/system/config/shaperinbound/wan")
        assert_true("if_shaping_enable = true (bool)" in output, "if_shaping_enable not set to true")

    def tearDown(self):
        try:
            self.spsessions[0].execute('shaper inbound %s interface disable' % self.wan_names)
            self.spsessions[0].close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
