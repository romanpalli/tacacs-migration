<h1>🔐 Cisco AAA / TACACS Migration Script</h1>

<h2>📖 Description</h2>
<p>
This script reads a CSV file containing Cisco devices and establishes an SSH connection to each device.
</p>

<p>For every device, the script:</p>
<ul>
  <li>Adds new TACACS servers</li>
  <li>Tests the new configuration</li>
  <li>Removes obsolete TACACS configuration</li>
  <li>Applies Authentication, Authorization, and Accounting (AAA)</li>
  <li>Implements a rollback strategy in case of failure</li>
  <li>Creates a detailed execution logfile</li>
</ul>

<hr>

<h2>⚙️ Prerequisites</h2>

<p>Before running the script, make sure to complete the following files:</p>
<ul>
  <li><code>devicelist.csv</code></li>
  <li><code>.env</code></li>
</ul>

<p>Then execute:</p>

<pre><code>python3 main.py</code></pre>

<hr>

<h2>🚧 Limitations</h2>
<ul>
  <li>Different Cisco IOS versions use different TACACS configuration syntax.</li>
  <li>This script supports <strong>only configurations where AAA servers are added to a server group</strong>.</li>
  <li>Only <strong>IPv4 configurations</strong> are supported.</li>
  <li>The script configures:
    <ul>
      <li>Authentication</li>
      <li>Authorization</li>
      <li>Accounting</li>
    </ul>
  </li>
</ul>

<hr>

<h2>🛠 Example Configuration</h2>

<pre><code>
aaa authorization exec default group aaa
aaa accounting system default start-stop group aaa
aaa accounting exec default start-stop group aaa
aaa accounting commands 15 default start-stop group aaa

tacacs server address ipv4 &lt;X.X.X.X&gt; key
tacacs server address ipv4 &lt;X.X.X.X&gt; key

aaa group server tacacs+
 server name &lt;SERVER_NAME&gt;
 server name &lt;SERVER_NAME&gt;
</code></pre>

<hr>

<h2>📂 Project Structure & File Overview</h2>

<h3><code>main.py</code></h3>
<p>
Entry point of the script.<br>
Run this file to execute the migration process.
</p>

<h3><code>data_manager.py</code></h3>
<ul>
  <li>Reads device data from <code>devicelist.csv</code></li>
  <li>Validates IPv4 addresses</li>
  <li>Prepares data for processing</li>
</ul>

<h3><code>network_device.py</code></h3>
<p>Defines the <strong>NetworkDevice</strong> class.</p>
<ul>
  <li>Updates AAA configuration</li>
  <li>Updates TACACS server configuration</li>
  <li>Handles rollback logic</li>
</ul>

<h3><code>connection_manager.py</code></h3>
<p>Handles SSH connectivity using <strong>Paramiko</strong>.</p>
<ul>
  <li>Establishes SSH sessions</li>
  <li>Sends commands</li>
  <li>Terminates sessions</li>
</ul>

<h3><code>log_execution.py</code></h3>
<p>Defines the logging class.</p>
<ul>
  <li>Creates the logfile</li>
  <li>Writes execution details</li>
  <li>Tracks success and failure states</li>
</ul>
