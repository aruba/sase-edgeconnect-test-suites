import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from api.common.cli_dependency import *
import threading

pytestmark = [
    pytest.mark.systemtest_vxoa_ids_perf,
    pytest.mark.test_ids_perf
]
class TestIDSPerf(SystemVxoaIDSPerfTemp, TestCase):
    """
    Verify CPU, Memory and Packet drops. 
    VXOA-60579 IDS Performance: Verify CPU, Memory and Packet drops 
    Features: IDS Performance / Intrusion Detection System
    author: lab_user
    """

    def init(self):
        self.tCli = TunnelsCli()
        self.restoreInterfaces(self.spsessions,self.sps)
        self.test_summary = ""

    def start_traffic(self):
        global tg_logs
        #output = os.system('tclsh testsuites/system/vxoa/ids_perf/test.tcl | tee /tmp/tg_logs.txt')
        output = os.system('tclsh %s | tee /tmp/tg_logs.txt' % (os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/test.tcl"))
        with open ("/tmp/tg_logs.txt", "r") as myfile:
            tg_logs=myfile.read()

    def collect_cpu_mem_usage_with_traffic(self):
        global cpu_mem_usage, pr_list
        cpu_mem_usage = {} 
        cpu_mem_usage['cpu'] = {}
        cpu_mem_usage['memory'] = {}
        first_iter = True
        for i in range(self.num_cpu):
            cpu_mem_usage['cpu'][i] = {}
            cpu_mem_usage['cpu'][i]['us'] = 0
            cpu_mem_usage['cpu'][i]['sy'] = 0
            cpu_mem_usage['cpu'][i]['total'] = 0
        for pr in pr_list:
            cpu_mem_usage[pr] = {}
            cpu_mem_usage[pr]['cpu'] = 0
            cpu_mem_usage[pr]['mem'] = 0
            cpu_mem_usage[pr]['virt'] = 0
            cpu_mem_usage[pr]['res'] = 0
        while(t1.is_alive()):
            results = self.parse_top(self.spsessions[0], pr_list=pr_list)
            #logging.info("results is: %s" % results)
            #logging.info("results is: %s" % cpu_mem_usage)
            for pr in pr_list:
                if results[pr]['cpu'] > cpu_mem_usage[pr]['cpu']:
                    cpu_mem_usage[pr]['cpu'] = round(results[pr]['cpu'],2)
                if results[pr]['mem'] > cpu_mem_usage[pr]['mem']:
                    cpu_mem_usage[pr]['mem'] = results[pr]['mem']
                if results[pr]['virt'] > cpu_mem_usage[pr]['virt']:
                    cpu_mem_usage[pr]['virt'] = results[pr]['virt']
                if results[pr]['res'] > cpu_mem_usage[pr]['res']:
                    cpu_mem_usage[pr]['res'] = results[pr]['res']
            for i in range(self.num_cpu):
                if results['cpu'][i]['total'] > cpu_mem_usage['cpu'][i]['total']:
                    cpu_mem_usage['cpu'][i]['total'] = results['cpu'][i]['total']
                    cpu_mem_usage['cpu'][i]['us'] = results['cpu'][i]['us']
                    cpu_mem_usage['cpu'][i]['sy'] = results['cpu'][i]['sy']
            if first_iter:
                cpu_mem_usage['memory']['mem_total'] = results['memory']['mem_total']
                cpu_mem_usage['memory']['mem_free'] = results['memory']['mem_free']
                cpu_mem_usage['memory']['mem_used'] = results['memory']['mem_used']
                cpu_mem_usage['memory']['mem_buff_cache'] = results['memory']['mem_buff_cache']
                cpu_mem_usage['memory']['swap_total'] = results['memory']['swap_total']
                cpu_mem_usage['memory']['swap_free'] = results['memory']['swap_free']
                cpu_mem_usage['memory']['swap_used'] = results['memory']['swap_used']
                cpu_mem_usage['memory']['swap_avail_mem'] = results['memory']['swap_avail_mem']
                first_iter = False
            else:
                if results['memory']['mem_free'] < cpu_mem_usage['memory']['mem_free']:
                    cpu_mem_usage['memory']['mem_free'] = results['memory']['mem_free']
                if results['memory']['mem_used'] > cpu_mem_usage['memory']['mem_used']:
                    cpu_mem_usage['memory']['mem_used'] = results['memory']['mem_used']
                if results['memory']['mem_buff_cache'] < cpu_mem_usage['memory']['mem_buff_cache']:
                    cpu_mem_usage['memory']['mem_buff_cache'] = results['memory']['mem_buff_cache']
                if results['memory']['swap_free'] < cpu_mem_usage['memory']['swap_free']:
                    cpu_mem_usage['memory']['swap_free'] = results['memory']['swap_free']
                if results['memory']['swap_used'] > cpu_mem_usage['memory']['swap_used']:
                    cpu_mem_usage['memory']['swap_used'] = results['memory']['swap_used']
                if results['memory']['swap_avail_mem'] < cpu_mem_usage['memory']['swap_avail_mem']:
                    cpu_mem_usage['memory']['swap_avail_mem'] = results['memory']['swap_avail_mem']
            time.sleep(10)
 
    def test_ids_perf(self):
        global t1, t2, cpu_mem_usage, pr_list
        pr_list = ['tunneld', 'Suricata-Main'] 

        self.connect_spirent_to_tb()
        self.step.genStep("Create interface labels on appliances")
        for sp in self.sps:
            self.set_label_sp(sp)
        # Update deployment profile
        for sp in self.sps:
            self.update_deployment_profile(sp, interfaces=self.interfaces[sp['name']], label_update=True,
                                               labels=self.labels[sp['name']], zone_update=True, zones=self.zones,
                                               fwmode_update=True, fwmodes=self.fwmodes)  # This is called to set labels, fwmodes and zones on interfaces
        # Enable IDS on Appliance
        self.step.genStep("Enable IDS on appliance using appliance CLI")
        self.enable_ids_with_sp_cli(self.spsessions[0])

        self.step.genStep("Verify that IDS is enabled on appliance")
        ids_status = self.is_ids_enabled(self.spsessions[0])
        assert_true(ids_status, 'IDS not enabled on %s' % self.spsessions[0].hostname)

        # Create tunnels
        self.step.genStep("Create tunnel between appliances")
        self.create_tunnels()

        # Enable SubnetSharing
        self.step.genStep("Enable SubnetSharing")
        self.enableSubnetSharing(sps=self.sps, rtmap_to_subshare=self.rtmap_default, add_local_lan=True, add_local_wan=True)

        # Add Route Policy to point to underlay tunnel created above
        self.addRoutePolicy(sps=self.sps)

        # Create security policies for IDS inspect
        self.step.genStep("Create security policies for IDS inspect")
        self.addSecurityPolicy(self.sps[0], src_zone="Default", dst_zone="Default", action="inspect",
                               priority=10)
        self.addSecurityPolicy(self.sps[1], src_zone="Default", dst_zone="Default", action="allow",
                               priority=10)

        self.step.genStep("Verify tunnel %s is up" % self.tunnel_name)
        for spsession in self.spsessions:
            tunnel_state = self.tCli.verifyTunnelUp(spsession, self.tunnel_name)
            assert_true(tunnel_state, "Tunnel %s not up on %s" % (self.tunnel_name, spsession.hostname))

        self.step.genStep("Copy latest rules into the appliance")
        self.copy_latest_rules(self.spsessions[0])

        self.step.genStep("Copy suricata license yaml file")
        self.copy_license_file(self.spsessions[0])

        self.step.genStep("Clear suricata stats")
        self.clear_stats(self.spsessions[0])

        self.step.genStep("Reboot appliance %s" % self.sps[0]['name'])
        rebootApp(self.spsessions[0])
        self.spsessions[0] = ApplianceSession(self.sp1)

        #### Test Begins #############

        test_status = 1
        failure_msg = ""
        self.test_summary = "\n%s \n \t\t\t\t TEST SUMMARY \n%s" % (100 * "=", 100 * "=")
        retVal = self.parse_show_version(self.spsessions[0])
        ecos_ver = retVal['ecos_ver']
        product_model = retVal['product_model']
        system_memory = retVal['system_memory']
        num_cpus = retVal['num_cpus']
        mystr = "\nECOS Version: %s\nProduct Model: %s\nSystem Memory: %s\nNumber of CPUs: %s\n\n" \
                        % (ecos_ver, product_model, system_memory, num_cpus)
        self.test_summary += mystr

        self.op_tunbug_l0_before_test_sp0 = self.spsessions[0].execute("tunbug l0")
        self.op_tunbug_l0_before_test_sp1 = self.spsessions[1].execute("tunbug l0")

        results = self.parse_top(self.spsessions[0], pr_list=pr_list)
        for pr in pr_list:
            mystr = "BEFORE TRAFFIC: %s : %s\n" % (pr, results[pr])
            logging.info(mystr)
            self.test_summary += mystr
        for i in range(self.num_cpu):
            mystr = "BEFORE TRAFFIC: CPU%s: %s\n" % (i, results['cpu'][i]['us'] + results['cpu'][i]['sy'])
            logging.info(mystr)
            self.test_summary += mystr
        mem_total = results['memory']['mem_total']
        mem_free = results['memory']['mem_free']
        mem_used = results['memory']['mem_used']
        mem_buff_cache = results['memory']['mem_buff_cache']
        swap_total = results['memory']['swap_total']
        swap_free = results['memory']['swap_free']
        swap_used = results['memory']['swap_used']
        swap_avail_mem = results['memory']['swap_avail_mem']
        mystr = "BEFORE TRAFFIC: Memory: total: %s; free: %s; used: %s; buff/cache: %s\n" \
                           % (mem_total, mem_free, mem_used, mem_buff_cache)
        logging.info(mystr)
        self.test_summary += mystr
        mystr = "BEFORE TRAFFIC: Swap Memory: total: %s; free: %s; used: %s; avail Mem: %s\n" \
                           % (swap_total, swap_free, swap_used, swap_avail_mem)
        logging.info(mystr)
        self.test_summary += mystr
        # Commenting cpu usage checks
        """
        if float(results['Suricata-Main']['cpu']) > self.suricata_cpu_threshold:
            test_status = 0
            failure_msg += "BEFORE TRAFFIC: Suricata-Main process cpu usage is greater than %s\n" % self.suricata_cpu_threshold
        if float(results['cpu'][1]['us']+results['cpu'][1]['sy']) > self.cpu1_threshold:
            test_status = 0
            failure_msg += "BEFORE TRAFFIC: CPU1 is greater than %s\n" % self.cpu1_threshold
        """

        t1 = threading.Thread(target=self.start_traffic) 
        t2 = threading.Thread(target=self.collect_cpu_mem_usage_with_traffic) 
        t1.start()
        t2.start()
        t1.join()
        t2.join()
        for pr in pr_list:
            mystr = "PEAK VALUES DURING TRAFFIC: %s : %s\n" % (pr, cpu_mem_usage[pr])
            logging.info(mystr)
            self.test_summary += mystr
        for i in range(self.num_cpu):
            mystr = "PEAK VALUES DURING TRAFFIC: CPU%s: %s\n" % (i, cpu_mem_usage['cpu'][i]['us'] + cpu_mem_usage['cpu'][i]['sy'])
            logging.info(mystr)
            self.test_summary += mystr
        mem_total = cpu_mem_usage['memory']['mem_total']
        mem_free = cpu_mem_usage['memory']['mem_free']
        mem_used = cpu_mem_usage['memory']['mem_used']
        mem_buff_cache = cpu_mem_usage['memory']['mem_buff_cache']
        swap_total = cpu_mem_usage['memory']['swap_total']
        swap_free = cpu_mem_usage['memory']['swap_free']
        swap_used = cpu_mem_usage['memory']['swap_used']
        swap_avail_mem = cpu_mem_usage['memory']['swap_avail_mem']
        mystr = "PEAK VALUES DURING TRAFFIC: Memory: total: %s; free: %s; used: %s; buff/cache: %s\n" \
                           % (mem_total, mem_free, mem_used, mem_buff_cache) 
        logging.info(mystr)
        self.test_summary += mystr
        mystr = "PEAK VALUES DURING TRAFFIC: Swap Memory: total: %s; free: %s; used: %s; avail Mem: %s\n" \
                           % (swap_total, swap_free, swap_used, swap_avail_mem) 
        logging.info(mystr)
        self.test_summary += mystr
        # Commenting cpu usage checks
        """
        if float(results['Suricata-Main']['cpu']) > self.suricata_cpu_threshold:
            test_status = 0
            failure_msg += "PEAK VALUES DURING TRAFFIC: Suricata-Main process cpu usage is greater than %s\n" % self.suricata_cpu_threshold
        if float(results['cpu'][1]['us']+results['cpu'][1]['sy']) > self.cpu1_threshold:
            test_status = 0
            failure_msg += "PEAK VALUES DURING TRAFFIC: CPU1 is greater than %s\n" % self.cpu1_threshold
        """

        logging.info("tg_logs is %s" % tg_logs)
        attempted = int(re.findall('Attempted +: +([0-9]+)', tg_logs, re.DOTALL)[-1])
        successful = int(re.findall('Successful +: +([0-9]+)', tg_logs, re.DOTALL)[-1])
        unsuccessful = int(re.findall('Unsuccessful +: +([0-9]+)', tg_logs, re.DOTALL)[-1])
        aborted = int(re.findall('Aborted +: +([0-9]+)', tg_logs, re.DOTALL)[-1])
        closed_with_error = int(re.findall('Closed with error +: +([0-9]+)', tg_logs, re.DOTALL)[-1])
        closed_with_reset = int(re.findall('Closed with reset +: +([0-9]+)', tg_logs, re.DOTALL)[-1])

        mystr = "CLIENT:\n Attempted: %s, Successful: %s, Unsuccessful: %s, Aborted: %s\n" % (attempted, successful, unsuccessful, aborted)
        logging.info(mystr)
        self.test_summary += mystr
        if (unsuccessful + aborted) > self.transaction_tolerance:
            #Commenting transaction status checks
            #test_status = 0
            #failure_msg += "CLIENT: Unsuccessful + Aborted Transactions is greater than %s" % self.transaction_tolerance 
            self.test_summary += "\n********** THERE ARE DATAPATH DROPS **********\n"

        mystr = "SERVER:\n Closed with error: %s, Closed with reset: %s\n" % (closed_with_error, closed_with_reset)
        logging.info(mystr)
        self.test_summary += mystr
        if (closed_with_error + closed_with_reset) > self.server_side_error_tolerance:
            #Commenting transaction status checks
            #test_status = 0
            #failure_msg += "SERVER: Closed with Error + Closed with Reset count is greater than %s" % self.server_side_error_tolerance 
            self.test_summary += "\n********** THERE ARE DATAPATH DROPS **********\n"
 
        self.step.genStep("Verify kernel drops")
        kernel_drops = self.capture_pkt_drops(self.spsessions[0])
        mystr = "Kernel Drops: %s\n" % kernel_drops
        logging.info(mystr)
        self.test_summary += mystr
        if kernel_drops > 0:
            test_status = 0
            failure_msg += "Kernel drops are observed; drops: %s" % kernel_drops

        time.sleep(10) 
        self.step.genStep("Collect CPU and Memory usage after 10 seconds after the traffic test")
        results = self.parse_top(self.spsessions[0], pr_list=pr_list) 
        for pr in pr_list:
            mystr = "AFTER TRAFFIC: %s : %s\n" % (pr, results[pr])
            logging.info(mystr)
            self.test_summary += mystr
        for i in range(self.num_cpu):
            mystr = "AFTER TRAFFIC: CPU%s: %s\n" % (i, results['cpu'][i]['us'] + results['cpu'][i]['sy'])
            logging.info(mystr)
            self.test_summary += mystr
        mem_total = results['memory']['mem_total']
        mem_free = results['memory']['mem_free']
        mem_used = results['memory']['mem_used']
        mem_buff_cache = results['memory']['mem_buff_cache']
        swap_total = results['memory']['swap_total']
        swap_free = results['memory']['swap_free']
        swap_used = results['memory']['swap_used']
        swap_avail_mem = results['memory']['swap_avail_mem']
        mystr = "AFTER TRAFFIC: Memory: total: %s; free: %s; used: %s; buff/cache: %s\n" \
                           % (mem_total, mem_free, mem_used, mem_buff_cache)
        logging.info(mystr)
        self.test_summary += mystr
        mystr = "AFTER TRAFFIC: Swap Memory: total: %s; free: %s; used: %s; avail Mem: %s" \
                           % (swap_total, swap_free, swap_used, swap_avail_mem)
        logging.info(mystr)
        self.test_summary += mystr
        # Commenting cpu usage checks
        """
        if float(results['Suricata-Main']['cpu']) > self.suricata_cpu_threshold:
            test_status = 0
            failure_msg += "AFTER TRAFFIC: Suricata-Main process cpu usage is greater than %s\n" % self.suricata_cpu_threshold
        if float(results['cpu'][1]['us']+results['cpu'][1]['sy']) > self.cpu1_threshold:
            test_status = 0
            failure_msg += "AFTER TRAFFIC: CPU1 is greater than %s\n" % self.cpu1_threshold
        """

        self.op_tunbug_l0_after_test_sp0 = self.spsessions[0].execute("tunbug l0")
        self.op_tunbug_l0_after_test_sp1 = self.spsessions[1].execute("tunbug l0")

        assert_true(test_status, failure_msg)

    def tearDown(self):
        logging.info("Inside treadown")

        # Disable IDS on Appliance
        self.step.genStep("Disable IDS on appliance %s using appliance CLI" % self.sps[0]['name'])
        self.disable_ids_with_sp_cli(self.spsessions[0])

        # Delete security policy created for IDS inspect
        self.step.genStep("Delete security policy created for IDS inspect")
        for sp in self.sps:
            src_zone_id = self.get_zone_id_from_sp(self.sps[0], zone_name=self.zones[0])
            dst_zone_id = src_zone_id
            self.delSecurityPolicy(smap='map1', from_zone_id=src_zone_id, to_zone_id=dst_zone_id, sps=[sp])

        # Delete tunnels
        self.step.genStep("Delete tunnels from appliances")
        self.delete_tunnels()

        self.step.genStep("Verify that IDS is disabled on appliance %s" % self.sps[0]['name'])
        ids_status = self.is_ids_enabled(self.spsessions[0])
        assert_false(ids_status, 'IDS did not get disabled on %s' % self.spsessions[0].hostname)

        self.test_summary += "\n%s" % (100 * "=") 
        self.test_summary += "\ntunbug l0 before test on %s:\n%s" % (self.sps[0]['name'], self.op_tunbug_l0_before_test_sp0)
        self.test_summary += "\ntunbug l0 before test on %s:\n%s" % (self.sps[1]['name'], self.op_tunbug_l0_before_test_sp1)
        self.test_summary += "\ntunbug l0 after test on %s:\n%s" % (self.sps[0]['name'], self.op_tunbug_l0_after_test_sp0)
        self.test_summary += "\ntunbug l0 after test on %s:\n%s" % (self.sps[1]['name'], self.op_tunbug_l0_after_test_sp1)
        logging.info(self.test_summary)
