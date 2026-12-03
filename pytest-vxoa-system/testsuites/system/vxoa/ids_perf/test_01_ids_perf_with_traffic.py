import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from api.common.cli_dependency import *
import threading

pytestmark = [
    pytest.mark.systemtest_vxoa_ids_perf,
    pytest.mark.test_01_ids_perf_with_traffic
]
class Test01IDSPerfWithTraffic(SystemVxoaIDSPerfTemp, TestCase):
    """
    Verify CPU, Memory and Packet drops. 
    VXOA-XXXXX Verify CPU, Memory and Packet drops 
    author: lab_user
    """

    def init(self):
        self.tCli = TunnelsCli()

    def start_traffic(self):
        global tg_logs
        output = os.system('tclsh /root/svn/vxoa_system_9.0/testsuites/system/vxoa/ids_perf/test.tcl | tee /tmp/tg_logs.txt')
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
            results = self.parse_top(self.sspsessions[0], pr_list=pr_list)
            logging.info("results is: %s" % results)
            logging.info("results is: %s" % cpu_mem_usage)
            for pr in pr_list:
                if results[pr]['cpu'] > cpu_mem_usage[pr]['cpu']:
                    cpu_mem_usage[pr]['cpu'] = results[pr]['cpu']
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
 
    def test_01_ids_perf_with_traffic(self):
        global t1, t2, cpu_mem_usage, pr_list
        test_summary = ""
        pr_list = ['tunneld', 'Suricata-Main'] 
        results = self.parse_top(self.sspsessions[0], pr_list=pr_list)
        for pr in pr_list:
            mystr = "BEFORE TRAFFIC: %s : %s\n" % (pr, results[pr])
            logging.info(mystr)
            test_summary += mystr
        for i in range(self.num_cpu):
            mystr = "BEFORE TRAFFIC: CPU%s: %s\n" % (i, results['cpu'][i]['us'] + results['cpu'][i]['sy'])
            logging.info(mystr)
            test_summary += mystr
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
        test_summary += mystr
        mystr = "BEFORE TRAFFIC: Swap Memory: total: %s; free: %s; used: %s; avail Mem: %s\n" \
                           % (swap_total, swap_free, swap_used, swap_avail_mem)
        logging.info(mystr)
        test_summary += mystr

        t1 = threading.Thread(target=self.start_traffic) 
        t2 = threading.Thread(target=self.collect_cpu_mem_usage_with_traffic) 
        t1.start()
        t2.start()
        t1.join()
        t2.join()
        for pr in pr_list:
            mystr = "PEAK VALUES DURING TRAFFIC: %s : %s\n" % (pr, cpu_mem_usage[pr])
            logging.info(mystr)
            test_summary += mystr
        for i in range(self.num_cpu):
            mystr = "PEAK VALUES DURING TRAFFIC: CPU%s: %s\n" % (i, cpu_mem_usage['cpu'][i]['us'] + cpu_mem_usage['cpu'][i]['sy'])
            logging.info(mystr)
            test_summary += mystr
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
        test_summary += mystr
        mystr = "PEAK VALUES DURING TRAFFIC: Swap Memory: total: %s; free: %s; used: %s; avail Mem: %s\n" \
                           % (swap_total, swap_free, swap_used, swap_avail_mem) 
        logging.info(mystr)
        test_summary += mystr

        logging.info("tg_logs is %s" % tg_logs)
        attempted = int(re.findall('Attempted +: +([0-9]+)', tg_logs, re.DOTALL)[-1])
        successful = int(re.findall('Successful +: +([0-9]+)', tg_logs, re.DOTALL)[-1])
        unsuccessful = int(re.findall('Unsuccessful +: +([0-9]+)', tg_logs, re.DOTALL)[-1])
        aborted = int(re.findall('Aborted +: +([0-9]+)', tg_logs, re.DOTALL)[-1])
        closed_with_error = int(re.findall('Closed with error +: +([0-9]+)', tg_logs, re.DOTALL)[-1])
        closed_with_reset = int(re.findall('Closed with reset +: +([0-9]+)', tg_logs, re.DOTALL)[-1])

        mystr = "CLIENT:\n Attempted: %s, Successful: %s, Unsuccessful: %s, Aborted: %s\n" % (attempted, successful, unsuccessful, aborted)
        logging.info(mystr)
        test_summary += mystr
        assert_true(successful == attempted, "Successful Transactions (%s) is not equal to Attempted Transactions (%s)" % (successful, attempted))

        mystr = "SERVER:\n Closed with error: %s, Closed with reset: %s\n" % (closed_with_error, closed_with_reset)
        logging.info(mystr)
        test_summary += mystr
        assert_true(closed_with_error == 0, "Closed with error counter is not zero")
        assert_true(closed_with_reset == 0, "Closed with reset counter is not zero")

        self.step.genStep("Verify kernel drops")
        drops = self.capture_pkt_drops(self.sspsessions[0])
        logging.info("capture.kernel_drops: %s" % drops)
        assert_true(drops == 0, "Packet drops are observed; drops: %s" % drops)

        time.sleep(10) 
        self.step.genStep("Collect CPU and Memory usage after 10 seconds after the traffic test")
        results = self.parse_top(self.sspsessions[0], pr_list=pr_list) 
        for pr in pr_list:
            mystr = "AFTER TRAFFIC: %s : %s\n" % (pr, results[pr])
            logging.info(mystr)
            test_summary += mystr
        for i in range(self.num_cpu):
            mystr = "AFTER TRAFFIC: CPU%s: %s\n" % (i, results['cpu'][i]['us'] + results['cpu'][i]['sy'])
            logging.info(mystr)
            test_summary += mystr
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
        test_summary += mystr
        mystr = "AFTER TRAFFIC: Swap Memory: total: %s; free: %s; used: %s; avail Mem: %s" \
                           % (swap_total, swap_free, swap_used, swap_avail_mem)
        logging.info(mystr)
        test_summary += mystr

        logging.info("\n %s \n \t\t TEST SUMMARY \n %s \n %s \n %s" % (50 * "=", 50 * "=", test_summary, 50 * "="))
