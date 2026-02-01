#include <iostream>
#include <string>
#include <iomanip>
using namespace std;

// ========================= 1. HELPERS =========================
// Input validation functions
int getPositiveInt() {
    int x;
    while (!(cin >> x) || x < 0) {
        cin.clear();
        while (cin.get() != '\n'); // clear input buffer
        cout << "Enter positive: ";
    }
    return x;
}

float getValidFloat() {
    float x;
    while (!(cin >> x)) {
        cin.clear();
        while (cin.get() != '\n'); // clear input buffer
        cout << "Enter float: ";
    }
    return x;
}

// ========================= 2. DATA NODES =========================
// Circular doubly linked list node for songs
struct Song {
    int id;
    string title;
    float rating;
    Song* next;
    Song* prev;
    Song(int i, string t, float r) : id(i), title(t), rating(r), next(nullptr), prev(nullptr) {}
};

// Stack node for history (LIFO)
struct HistoryNode {
    string title;
    HistoryNode* next;
    HistoryNode(string t) : title(t), next(nullptr) {}
};

// Queue node for playlist queue (FIFO)
struct QueueNode {
    string title;
    QueueNode* next;
    QueueNode(string t) : title(t), next(nullptr) {}
};

// BST node for searching songs by title
struct BSTNode {
    string title;
    int id;
    BSTNode* left;
    BSTNode* right;
    BSTNode(string t, int i) : title(t), id(i), left(nullptr), right(nullptr) {}
};

// ========================= 3. SEARCH TREE (BST) =========================
class SearchTree {
    BSTNode* root;

    BSTNode* insertRec(BSTNode* node, string t, int id) {
        if (!node) return new BSTNode(t, id);
        if (t < node->title) node->left = insertRec(node->left, t, id);
        else if (t > node->title) node->right = insertRec(node->right, t, id);
        return node;
    }

    void searchRec(BSTNode* node, string t) {
        if (!node) { cout << "Not found\n"; return; }
        if (t == node->title) { cout << "Found: " << node->title << " (ID:" << node->id << ")\n"; return; }
        if (t < node->title) searchRec(node->left, t);
        else searchRec(node->right, t);
    }

public:
    SearchTree() : root(nullptr) {}
    void insert(string t, int id) { root = insertRec(root, t, id); }
    void search(string t) { searchRec(root, t); }
};

// ========================= 4. HISTORY STACK =========================
class HistoryStack {
    HistoryNode* top;
public:
    HistoryStack() : top(nullptr) {}
    
    void push(string t) {
        HistoryNode* n = new HistoryNode(t);
        n->next = top;
        top = n;
    }

    void show() {
        if (!top) { cout << "History empty\n"; return; }
        HistoryNode* temp = top;
        while (temp) {
            cout << "-> " << temp->title << "\n";
            temp = temp->next;
        }
    }
};

// ========================= 5. QUEUE =========================
class PlayQueue {
    QueueNode* front;
    QueueNode* rear;
public:
    PlayQueue() : front(nullptr), rear(nullptr) {}

    void enqueue(string t) {
        QueueNode* n = new QueueNode(t);
        if (!rear) { front = rear = n; return; }
        rear->next = n;
        rear = n;
    }

    string dequeue() {
        if (!front) return "";
        QueueNode* temp = front;
        string t = temp->title;
        front = front->next;
        if (!front) rear = nullptr;
        delete temp;
        return t;
    }

    void show() {
        if (!front) { cout << "Queue empty\n"; return; }
        QueueNode* temp = front;
        while (temp) {
            cout << "[" << temp->title << "]\n";
            temp = temp->next;
        }
    }
};

// ========================= 6. PLAYLIST MANAGER =========================
class Playlist {
    Song* head;
    Song* tail;
    HistoryStack history;
    PlayQueue queue;
    SearchTree searchIndex;

public:
    Playlist() : head(nullptr), tail(nullptr) {}

    bool isEmpty() { return head == nullptr; }

    bool idExists(int id) {
        if (!head) return false;
        Song* t = head;
        do {
            if (t->id == id) return true;
            t = t->next;
        } while (t != head);
        return false;
    }

    void addSong() {
        cout << "ID:"; 
        int id = getPositiveInt();
        if (idExists(id)) { cout << "ID exists\n"; return; }

        cout << "Title:"; 
        string t; cin.ignore(); getline(cin, t);

        float r; 
        do { cout << "Rating:"; r = getValidFloat(); } while (r < 1.0 || r > 5.0);

        Song* s = new Song(id, t, r);

        if (!head) { 
            head = tail = s; 
            head->next = head->prev = head; 
        } else {
            tail->next = s; s->prev = tail; s->next = head; head->prev = s; tail = s;
        }

        searchIndex.insert(t, id);
        cout << "Song added!\n";
    }

    void showAll() {
        if (isEmpty()) return;
        Song* t = head;
        do {
            cout << t->id << " | " << t->title << " | " << t->rating << "\n";
            t = t->next;
        } while (t != head);
    }

    void playByID() {
        if (isEmpty()) return;
        cout << "ID:"; in
