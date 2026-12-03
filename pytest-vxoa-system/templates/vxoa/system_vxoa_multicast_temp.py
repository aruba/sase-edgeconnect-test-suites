import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

class SystemVxoaMulticastTemp(FlowsHelpers):
    """
    Steps of this template:
    1. Enable Multicast and PIM , IGMP on interfaces on SP ECVA & ECVC appliances , configure static rp <redacted-ip> (ip address of ECVA)
    2. Used MGEN or Cisco router to send join/report messages
    3. Check output
    author: ytan
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        pass

    #Overload the 'after' method for some special cases
    def after(self):
        pass

    def before(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['sqamc-tg1', 'sqamc-tg2', 'sqamc-tg3', 'sqamc-tg4', 'sqamc-tg5'], params_match_rule = 'full')
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tga2 = self.tgs_info[1]  # Traffic Generator A2
        self.tgb = self.tgs_info[2]  # Traffic Generator B
        self.tgb2 = self.tgs_info[3]  # Traffic Generator B
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b'),
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.vr_names = ["VR1", "VR2", "VR3"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")

        if self.beyond819:
            self.step.genStep('Starting to test the function of Multicast.')
        else:
            self.step.genStep("Exit because this version doesn't support Multicast.")
            sys.exit(0)

        self.init()

    def do_additionalwork(self):
        pass

    def systemMulticastTemp(self):
        self.before()
        self.configRP()
        self.do_additionalwork()
        self.checkOutput()
        self.after()

    def verifyMulticastEnabled(self, session, loops=80):
        self.step.genStep('Verify multicast enabled.')
        for i in range(loops):
            output = session.execute("show pim mroute")
            if "Display data unavailable" in output:
                time.sleep(5)
            elif "Incoming Intf" in output:
                return True
            else:
                time.sleep(2)
        return False

    def verifyMulticastDisabled(self, session, loops=30):
        self.step.genStep('Verify multicast disabled.')
        for i in range(loops):
            output = session.execute("show pim mroute")
            if "Display data unavailable" in output:
                return True
            else:
                time.sleep(2)
        return False

    def configMulticast(self, session, status = "enable"):
        self.step.genStep('Configure multicast %s.' % status)
        session.execute("multicast %s" % status, timeout=30)
        if status == "disable":
            running_config = [x for x in session.execute("show running-config").splitlines() if x.strip().startswith("pim") or x.strip().startswith("igmp")]
            for line in running_config:
                session.execute("no %s" % line)

    def configPimIgmp(self, session, interfaces = ["lan0"]):
        for interface in interfaces:
            self.step.genStep('Configure PIM/IGMP on %s.' % interface)
            session.execute("pim interface %s enable" % interface)
            session.execute("igmp interface %s enable" % interface)
        time.sleep(2)

    def configRP(self, session, interface_ip=(lab_credentials.get('ip_1188'))):
        self.step.genStep('Configure RP with %s.' % interface_ip)
        session.execute("pim rp ip %s" % interface_ip)
        session.execute("wr m")
        time.sleep(2)
        self.step.genInfo(session.execute("show pim rp" ))

    def sendMulticastTraffic(self, session, multicast_ip = (lab_credentials.get('ip_3148')), timeout=10):
        self.step.genStep('Send Multicast traffic to %s.' % multicast_ip)
        session.execute("iperf -c %s -b 0.01m -u -l 100 --num 1000000 -T 5" % multicast_ip, timeout=timeout)

    def configTGJoin(self, session, multicast_ip = (lab_credentials.get('ip_3148')), timeout=10):
        self.step.genStep('Configure tg to join.')
        session.execute('killall iperf')
        session.execute("iperf -s -u -B %s" % multicast_ip, timeout=timeout)

    def configTGLeave(self, session):
        self.step.genStep('Configure tg to leave.')
        output = session.execute('\003')
        self.step.genInfo(output)

    def configVRJoin(self, session, multicast_ip = (lab_credentials.get('ip_3148')), version="3"):
        self.step.genStep('Configure VR to join.')
        session.execute('configure terminal')
        session.execute('interface g1')
        session.execute('ip igmp version %s' % version)
        session.execute("ip igmp join-group %s" % multicast_ip)
        session.execute('end')
        session.execute('write memory')

    def configVRLeave(self, session, multicast_ip=(lab_credentials.get('ip_3148'))):
        self.step.genStep('Configure VR to leave.')
        session.execute('configure terminal')
        session.execute('interface g1')
        session.execute("no ip igmp join-group %s" % multicast_ip)
        session.execute('end')
        session.execute('write memory')

    def getMrouteTable(self, session):
        output = session.execute("show pim mroute")
        return output

    def getRPTable(self, session):
        output = session.execute("show pim rp")
        return output

    def getNeighbors(self, session):
        output = session.execute("show pim neighbors")
        return output

    def verifyMulticastRoute(self, spsession, session, type="tg", version="3"):
        if type == "tg" or type == "appliance":
            self.configTGJoin(session, multicast_ip=(lab_credentials.get('ip_3148')))
            find = False
            for i in range(100):
                output = self.getMrouteTable(spsession)
                if ("(*," + lab_credentials.get('ip_3148') + ")") in output:
                    find = True
                    break
                else:
                    time.sleep(5)
            assert_true(find, (lab_credentials.get('ip_3148') + " is not report to rp"))

            self.configTGLeave(session)
            find = True
            for i in range(100):
                output = self.getMrouteTable(spsession)
                if ("(*," + lab_credentials.get('ip_3148') + ")") in output:
                    time.sleep(3)
                else:
                    find = False
                    break
            assert_false(find, (lab_credentials.get('ip_3148') + " is not leave from rp"))
        elif type == "vr":
            self.configVRJoin(session, multicast_ip=(lab_credentials.get('ip_3148')), version=version)
            find = False
            for i in range(100):
                output = self.getMrouteTable(spsession)
                if ("(*," + lab_credentials.get('ip_3148') + ")") in output:
                    find = True
                    break
                else:
                    time.sleep(5)
            assert_true(find, (lab_credentials.get('ip_3148') + " is not report to rp"))

            self.configVRLeave(session)
            find = True
            for i in range(100):
                output = self.getMrouteTable(spsession)
                if ("(*," + lab_credentials.get('ip_3148') + ")") in output:
                    time.sleep(5)
                else:
                    find = False
                    break
            assert_false(find, (lab_credentials.get('ip_3148') + " is not leave from rp"))

    def tearDown_Case(self):
        pass

    def tearDown(self):
        try:
            self.tearDown_Case()
            self.configMulticast(self.spsessions[0], status="disable")
            for sess in self.tgs_info:
                sess["tgsess"].execute("killall -9 iperf")
            self.step.genStep('Restore all settings.')
            clearAllTgInfos(self.tgs_info)
            clearAllVRInfo(self.vrs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)