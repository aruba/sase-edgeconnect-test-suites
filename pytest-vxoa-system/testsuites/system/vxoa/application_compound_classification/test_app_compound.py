import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound
]
class TestAppCompoundRules(SystemVxoaAppCompoundClassificationTemp, TestCase):

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep('Set up.')

    def test_app_compound_(self):
        self.step.genStep('Execute.')

    def tearDown(self):
        self.step.genStep('Tear Down.')
