// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract Bids {
    struct Bid {
        uint256 price;
        uint256 timestamp;
        address bidder;
        string status;
    }
    
    Bid[] public bids;
    
    event BidSubmitted(uint256 price, uint256 timestamp, address bidder);
    event BidStatusChanged(uint256 bidId, string status);
    
    function submitBid(uint256 _price) public {
        bids.push(Bid(_price, block.timestamp, msg.sender, "Pending"));
        emit BidSubmitted(_price, block.timestamp, msg.sender);
    }
    
    function updateBidStatus(uint256 _bidId, string memory _status) public {
        require(_bidId < bids.length, "Bid does not exist");
        bids[_bidId].status = _status;
        emit BidStatusChanged(_bidId, _status);
    }
}