// ctg_top.v - registered wrapper around the combinational forest.
// Write the 21 features one per clock (address 0 = LB ... 20 = Tendency),
// then pulse start. The answer appears one clock later.
module ctg_top (
    input  wire       clk,
    input  wire       rst,
    input  wire       wr_en,
    input  wire [4:0] wr_addr,
    input  wire [8:0] wr_data,
    input  wire       start,
    output reg        valid,
    output reg  [1:0] cls,        // 0 normal, 1 suspect, 2 pathologic
    output wire       alarm       // high when the last answer was not normal
);
    localparam N = 21;
    reg  [9*N-1:0] x;
    wire [1:0]     result;

    forest u_forest (.x(x), .cls(result));

    integer i;
    always @(posedge clk) begin
        if (rst) begin
            x <= 0; valid <= 1'b0; cls <= 2'd0;
        end else begin
            for (i = 0; i < N; i = i + 1)
                if (wr_en && wr_addr == i) x[9*i +: 9] <= wr_data;
            valid <= start;
            if (start) cls <= result;
        end
    end

    assign alarm = (cls != 2'd0);
endmodule
