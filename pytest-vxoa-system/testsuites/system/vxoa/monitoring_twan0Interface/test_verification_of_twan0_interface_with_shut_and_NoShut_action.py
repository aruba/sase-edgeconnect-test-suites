import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import re
import time


pytestmark = [
    pytest.mark.twan0_ecsp,
    pytest.mark.test_verification_of_twan0_interface_with_shut_and_NoShut_action
]
class Test_verification_of_twan0_interface_with_shut_and_NoShut_action(TestCase):
    """
    VXOA-61604
    twan0 interface shut no shut action,verify Admin up and Link Up status
    in iteration
    author: Natasha
    """

    def init(self):
        self.interface = 'twan0'
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.step = StepGenerator(self.__class__.__doc__)

    def test_verification_of_twan0_interface_with_shut_and_NoShut_action(self):
        self.init()
        output = self.spsessions[0].execute("show interfaces %s" % self.interface)
        Linkup = re.findall(r'Link up:(.*)', output)[0].strip()
        AdminUp = re.findall(r'Admin up:(.*)', output)[0].strip()

        self.step.genInfo("Verify Link Up and Admin Up status")
        if Linkup == "no" and AdminUp == "no":
            self.step.genInfo("Link Up and Admin Up status is No, No shut interface twan0 ")
            self.spsessions[0].execute("no interface %s shutdown" % self.interface)
            time.sleep(10)
            output = self.spsessions[0].execute("show interfaces %s" % self.interface)
            Linkup = re.findall(r'Link up:(.*)', output)[0].strip()
            AdminUp = re.findall(r'Admin up:(.*)', output)[0].strip()

        waitUntill = [120,60,5,2]
        now = time.time()
        stopTimer = now + 36000
        itercount = 0
        while True:
            if time.time() < stopTimer:
                if ((Linkup == "yes") and (AdminUp == "yes")):
                    itercount = itercount + 1
                    self.step.genInfo("Iteration Count %s" % itercount)
                    for i in range(len(waitUntill)):
                        self.spsessions[0].execute("interface %s shutdown" % self.interface)
                        time.sleep(waitUntill[i])
                        self.spsessions[0].execute("no interface %s shutdown" % self.interface)
                        time.sleep(10)
                        output = self.spsessions[0].execute("show interfaces %s" % self.interface)
                        Linkup = re.findall(r'Link up:(.*)', output)[0].strip()
                        AdminUp = re.findall(r'Admin up:(.*)', output)[0].strip()
                        if Linkup == "yes" and AdminUp == "yes":
                            self.spsessions[0].execute("interface twan0 speed-duplex auto/auto")
                            time.sleep(waitUntill[i])
                            self.spsessions[0].execute("interface twan0 speed-duplex 10000/full")
                            time.sleep(10)
                            output = self.spsessions[0].execute("show interfaces %s" % self.interface)
                            Linkup = re.findall(r'Link up:(.*)', output)[0].strip()
                            AdminUp = re.findall(r'Admin up:(.*)', output)[0].strip()
                            if Linkup == "yes" and AdminUp == "yes":
                                continue
                            else:
                                raise Exception("twan0 interface is not up in time %s." % waitUntill[i])

                        else:
                            raise Exception("twan0 interface is not up in time %s." % waitUntill[i] )

                elif Linkup == "no" and AdminUp == "yes":
                    raise Exception("twan0 interface is not up.")

            else:
                self.step.genInfo("Time out Iteration Count %s" % itercount)
                break
        self.step.genInfo("Iteration Count %s" % itercount)


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)