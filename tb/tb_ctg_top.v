// Runs every row of the dataset through ctg_top and logs the answers.
`timescale 1ns/1ps
module tb_ctg_top;
    localparam ROWS = 2126, N = 21;
    reg clk = 0, rst = 1; always #5 clk = ~clk;
    reg wr_en = 0, start = 0; reg [4:0] wr_addr = 0; reg [8:0] wr_data = 0;
    wire valid, alarm; wire [1:0] cls;
    ctg_top dut (.clk(clk), .rst(rst), .wr_en(wr_en), .wr_addr(wr_addr), .wr_data(wr_data),
                 .start(start), .valid(valid), .cls(cls), .alarm(alarm));
    reg [8:0] v [0:ROWS*N-1];
    integer r, k, f;
    initial begin
        $readmemh("tb/vectors.mem", v);
        f = $fopen("tb/rtl_out.txt", "w");
        repeat (3) @(negedge clk); rst = 0;
        for (r = 0; r < ROWS; r = r + 1) begin
            for (k = 0; k < N; k = k + 1) begin
                wr_en = 1; wr_addr = k; wr_data = v[r*N+k]; @(negedge clk);
            end
            wr_en = 0; start = 1; @(negedge clk);     // exactly one clock from start to answer
            start = 0;
            if (!valid) begin $display("FAIL: valid not set after one clock"); $finish; end
            if (alarm !== (cls != 0)) begin $display("FAIL: alarm"); $finish; end
            $fdisplay(f, "%0d", cls);
        end
        $fclose(f); $display("simulated %0d rows", ROWS); $finish;
    end
endmodule
