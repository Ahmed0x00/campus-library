// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract LibraryRegistry {
    address public admin;
    bool public paused;
    uint256 public totalBooks;
    uint256 public totalBorrows;
    uint256 public totalReturns;
    uint256 public totalTransactions;

    mapping(address => string) public userProfiles;
    mapping(address => bool) public hasRegistered;
    
    struct Book {
        uint256 id;
        string isbn;
        string title;
        string author;
        uint256 totalCopies;
        uint256 availableCopies;
        bool active;
    }

    mapping(uint256 => Book) public books;
    mapping(address => mapping(uint256 => uint256)) public userBookBorrowCount;

    event UserRegistered(address indexed user, string name);
    event BookAdded(uint256 indexed bookId, string title);
    event BookUpdated(uint256 indexed bookId, string title);
    event BookBorrowed(uint256 indexed bookId, address indexed user, uint256 timestamp);
    event BookReturned(uint256 indexed bookId, address indexed user, uint256 timestamp);
    event Paused(address indexed admin);
    event Resumed(address indexed admin);
    event OwnershipTransferred(address indexed oldAdmin, address indexed newAdmin);

    modifier onlyOwner() {
        require(msg.sender == admin, "Not authorized");
        _;
    }

    modifier whenNotPaused() {
        require(!paused, "System is paused");
        _;
    }

    constructor() {
        admin = msg.sender;
    }

    function getAdmin() external view returns (address) {
        return admin;
    }

    function registerUser(string calldata name) external {
        require(!hasRegistered[msg.sender], "User already registered");
        userProfiles[msg.sender] = name;
        hasRegistered[msg.sender] = true;
        totalTransactions++;
        emit UserRegistered(msg.sender, name);
    }

    function addBook(
        string calldata isbn,
        string calldata title,
        string calldata author,
        uint256 copies
    ) external onlyOwner {
        totalBooks++;
        uint256 newBookId = totalBooks;
        books[newBookId] = Book({
            id: newBookId,
            isbn: isbn,
            title: title,
            author: author,
            totalCopies: copies,
            availableCopies: copies,
            active: true
        });
        totalTransactions++;
        emit BookAdded(newBookId, title);
    }

    function updateBook(
        uint256 bookId,
        string calldata title,
        string calldata author,
        uint256 totalCopies,
        uint256 availableCopies,
        bool active
    ) external onlyOwner {
        require(bookId > 0 && bookId <= totalBooks, "Book does not exist");
        Book storage b = books[bookId];
        b.title = title;
        b.author = author;
        b.totalCopies = totalCopies;
        b.availableCopies = availableCopies;
        b.active = active;
        totalTransactions++;
        emit BookUpdated(bookId, title);
    }

    function batchAddOrUpdateBooks(
        uint256[] calldata ids,
        string[] calldata isbns,
        string[] calldata titles,
        string[] calldata authors,
        uint256[] calldata totalCopiesArray,
        uint256[] calldata availableCopiesArray,
        bool[] calldata actives
    ) external onlyOwner {
        require(
            ids.length == isbns.length &&
            ids.length == titles.length &&
            ids.length == authors.length &&
            ids.length == totalCopiesArray.length &&
            ids.length == availableCopiesArray.length &&
            ids.length == actives.length,
            "Array lengths must match"
        );

        for (uint256 i = 0; i < ids.length; i++) {
            uint256 id = ids[i];
            if (id == 0) {
                // Add new book
                totalBooks++;
                uint256 newBookId = totalBooks;
                books[newBookId] = Book({
                    id: newBookId,
                    isbn: isbns[i],
                    title: titles[i],
                    author: authors[i],
                    totalCopies: totalCopiesArray[i],
                    availableCopies: availableCopiesArray[i],
                    active: actives[i]
                });
                emit BookAdded(newBookId, titles[i]);
            } else {
                // Update existing book
                require(id > 0 && id <= totalBooks, "Book does not exist");
                Book storage b = books[id];
                b.isbn = isbns[i];
                b.title = titles[i];
                b.author = authors[i];
                b.totalCopies = totalCopiesArray[i];
                b.availableCopies = availableCopiesArray[i];
                b.active = actives[i];
                emit BookUpdated(id, titles[i]);
            }
        }
        totalTransactions++;
    }

    function borrowBook(uint256 bookId) external whenNotPaused {
        require(hasRegistered[msg.sender], "Must register first");
        require(bookId > 0 && bookId <= totalBooks, "Book does not exist");
        Book storage b = books[bookId];
        require(b.active, "Book is not active");
        require(b.availableCopies > 0, "No copies available");

        b.availableCopies--;
        userBookBorrowCount[msg.sender][bookId]++;
        totalBorrows++;
        totalTransactions++;
        
        emit BookBorrowed(bookId, msg.sender, block.timestamp);
    }

    function returnBook(uint256 bookId) external whenNotPaused {
        require(hasRegistered[msg.sender], "Must register first");
        require(bookId > 0 && bookId <= totalBooks, "Book does not exist");
        require(userBookBorrowCount[msg.sender][bookId] > 0, "No borrowed copy");

        Book storage b = books[bookId];
        b.availableCopies++;
        userBookBorrowCount[msg.sender][bookId]--;
        totalReturns++;
        totalTransactions++;
        
        emit BookReturned(bookId, msg.sender, block.timestamp);
    }

    function pause() external onlyOwner {
        paused = true;
        totalTransactions++;
        emit Paused(msg.sender);
    }

    function resume() external onlyOwner {
        paused = false;
        totalTransactions++;
        emit Resumed(msg.sender);
    }

    function transferOwnership(address newAdmin) external onlyOwner {
        require(newAdmin != address(0), "New admin is zero address");
        address oldAdmin = admin;
        admin = newAdmin;
        totalTransactions++;
        emit OwnershipTransferred(oldAdmin, newAdmin);
    }
}
